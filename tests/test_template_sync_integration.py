import pathlib
import subprocess
import sys
import unittest


class TemplateSyncIntegrationTests(unittest.TestCase):
    def test_frozen_app_uses_current_bundle_not_stale_runtime(self):
        src = pathlib.Path(__file__).resolve().parents[1] / "src"
        script = """
import logging
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, sys.argv[1])
sys.modules["customtkinter"] = MagicMock()
sys.modules["winreg"] = MagicMock()
import main
from file_sync import FileSync

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    bundle_data = root / "bundle" / "data"
    runtime_data = root / "runtime" / "data"
    target = root / "Dokumente" / "Datei-Vorlagen"
    (bundle_data / "Datei-Vorlagen").mkdir(parents=True)
    (bundle_data / "Aktualisierungen").mkdir()
    (runtime_data / "Datei-Vorlagen" / "Firma").mkdir(parents=True)
    (target / "Firma").mkdir(parents=True)
    (bundle_data / "Aktualisierungen" / "alt.dotx").write_bytes(b"old")
    (runtime_data / "Datei-Vorlagen" / "Firma" / "alt.dotx").write_bytes(b"old")
    existing = target / "Firma" / "alt.dotx"
    existing.write_bytes(b"old")
    gui = main.PCKonfiguratorGUI.__new__(main.PCKonfiguratorGUI)
    gui.app_dir = root / "runtime"
    gui.file_sync = FileSync()
    gui.logger = logging.getLogger(__name__)
    gui._sync_building_blocks_backup = lambda _: {"success": True}
    with patch.object(main.sys, "frozen", True, create=True), \\
         patch.object(main, "get_bundle_root", return_value=root / "bundle"), \\
         patch.object(main, "get_documents_directory", return_value=root / "Dokumente"), \\
         patch.object(main, "sync_contact_data_shortcut", return_value={"success": True}):
        result = gui._sync_file_templates({"use_documents_folder": True})
    assert result["success"], result
    assert result["deleted_files"] == 1, result
    assert not existing.exists()
    drive = root / "Benutzerziel"
    drive_target = Path(str(drive) + "\\\\") / "Datei-Vorlagen"
    (drive_target / "Firma").mkdir(parents=True)
    drive_file = drive_target / "Firma" / "alt.dotx"
    drive_file.write_bytes(b"old")
    with patch.object(main.sys, "frozen", True, create=True), \\
         patch.object(main, "get_bundle_root", return_value=root / "bundle"), \\
         patch.object(main, "sync_contact_data_shortcut", return_value={"success": True}):
        result = gui._sync_file_templates({"use_documents_folder": False, "target_drive": str(drive)})
    assert result["success"] and result["deleted_files"] == 1, result
    assert not drive_file.exists()
"""
        result = subprocess.run(
            [sys.executable, "-c", script, str(src)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
