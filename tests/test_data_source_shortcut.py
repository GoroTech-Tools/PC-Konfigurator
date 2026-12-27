import os
import pathlib
import sys
import tempfile
import types
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import data_source_shortcut


class ContactDataShortcutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        self.templates = self.root / "selected" / "Datei-Vorlagen"
        self.target = (
            self.templates / "Duisdorfer BüroKonzept KG"
            / "Datenquellen" / "Kontaktdaten DBK.xlsx"
        )
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(b"existing workbook")
        self.documents = self.root / "redirected documents"
        self.pythoncom = types.ModuleType("pythoncom")
        self.pythoncom.CoInitialize = MagicMock()
        self.pythoncom.CoUninitialize = MagicMock()
        self.shortcut = MagicMock()
        self.shell = MagicMock()
        self.shell.CreateShortcut.return_value = self.shortcut
        client = types.ModuleType("win32com.client")
        client.Dispatch = MagicMock(return_value=self.shell)
        win32com = types.ModuleType("win32com")
        win32com.client = client
        self.modules = {"pythoncom": self.pythoncom, "win32com": win32com, "win32com.client": client}

    def run_sync(self):
        with (
            patch.object(data_source_shortcut.sys, "platform", "win32"),
            patch.object(data_source_shortcut, "get_documents_directory", return_value=self.documents),
            patch.dict(sys.modules, self.modules),
        ):
            return data_source_shortcut.sync_contact_data_shortcut(self.templates)

    def test_creates_and_refreshes_link_to_selected_template(self):
        for _ in range(2):
            self.assertTrue(self.run_sync()["success"])
        folder = self.documents / "Meine Datenquellen"
        self.assertTrue(folder.is_dir())
        self.shell.CreateShortcut.assert_called_with(str(folder / "Kontaktdaten DBK.lnk"))
        self.assertEqual(self.shortcut.TargetPath, str(self.target))
        self.assertEqual(self.shortcut.WorkingDirectory, str(self.target.parent))
        self.assertEqual(self.shortcut.Save.call_count, 2)
        self.assertEqual(self.pythoncom.CoUninitialize.call_count, 2)
        self.assertEqual(self.target.read_bytes(), b"existing workbook")

    def test_uses_existing_english_folder(self):
        folder = self.documents / "My Data Sources"
        folder.mkdir(parents=True)
        self.assertTrue(self.run_sync()["success"])
        self.shell.CreateShortcut.assert_called_once_with(str(folder / "Kontaktdaten DBK.lnk"))
        self.assertFalse((self.documents / "Meine Datenquellen").exists())

    def test_prefers_existing_german_folder_if_both_exist(self):
        german = self.documents / "Meine Datenquellen"
        german.mkdir(parents=True)
        (self.documents / "My Data Sources").mkdir()
        self.assertTrue(self.run_sync()["success"])
        self.shell.CreateShortcut.assert_called_once_with(str(german / "Kontaktdaten DBK.lnk"))

    def test_missing_target_does_not_create_or_modify_link(self):
        self.target.unlink()
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertIn("Datenquelle nicht gefunden", result["error"])
        self.shell.CreateShortcut.assert_not_called()
        self.assertFalse(self.documents.exists())

    def test_relative_template_target_is_saved_as_absolute_path(self):
        relative_templates = pathlib.Path(os.path.relpath(self.templates))
        with (
            patch.object(data_source_shortcut.sys, "platform", "win32"),
            patch.object(data_source_shortcut, "get_documents_directory", return_value=self.documents),
            patch.dict(sys.modules, self.modules),
        ):
            result = data_source_shortcut.sync_contact_data_shortcut(relative_templates)

        self.assertTrue(result["success"])
        self.assertTrue(pathlib.Path(self.shortcut.TargetPath).is_absolute())
        self.assertEqual(pathlib.Path(self.shortcut.TargetPath), self.target.resolve())

    def test_save_failure_is_reported_and_com_is_released(self):
        self.shortcut.Save.side_effect = OSError("Zugriff verweigert")
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertIn("Zugriff verweigert", result["error"])
        self.pythoncom.CoUninitialize.assert_called_once_with()

    def test_save_falls_back_to_a_local_temporary_shortcut(self):
        calls = {"count": 0}

        def create_shortcut(path):
            shortcut = MagicMock()

            def save():
                calls["count"] += 1
                if calls["count"] == 1:
                    raise OSError("STG_E_LOCKED")
                pathlib.Path(path).touch()

            shortcut.Save.side_effect = save
            return shortcut

        self.shell.CreateShortcut.side_effect = create_shortcut
        result = self.run_sync()

        self.assertTrue(result["success"])
        self.assertEqual(calls["count"], 2)
        link = self.documents / "Meine Datenquellen" / "Kontaktdaten DBK.lnk"
        self.assertTrue(link.is_file())


if __name__ == "__main__":
    unittest.main()
