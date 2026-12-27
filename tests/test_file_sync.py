import errno
import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from file_sync import FileSync
import fs_retry


class RobocopyCompletenessTests(unittest.TestCase):
    def test_interrupted_robocopy_uses_python_fallback(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()

            with patch.dict("os.environ", {"PCONFIG_RUNTIME_ROOT": temp_dir}):
                with patch(
                    "file_sync.subprocess.run",
                    return_value=types.SimpleNamespace(
                        returncode=0xC000013A, stdout="", stderr=""
                    ),
                ):
                    with patch.object(
                        FileSync,
                        "_sync_with_python",
                        return_value={"success": True, "message": "fallback"},
                    ) as fallback:
                        result = FileSync()._sync_with_robocopy(source, target)

        fallback.assert_called_once_with(source, target)
        self.assertTrue(result["success"])
        self.assertEqual(result["robocopy_exit_code"], 0xC000013A)

    def test_reports_source_files_missing_after_successful_robocopy(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            (source / "new folder").mkdir(parents=True)
            (source / "new folder" / "new-template.dotx").write_text("template")
            target.mkdir()

            with patch.dict("os.environ", {"PCONFIG_RUNTIME_ROOT": temp_dir}):
                with patch(
                    "file_sync.subprocess.run",
                    return_value=types.SimpleNamespace(
                        returncode=1, stdout="", stderr=""
                    ),
                ):
                    result = FileSync()._sync_with_robocopy(source, target)

        self.assertFalse(result["success"])
        self.assertIn("new folder/new-template.dotx", result["error"])


class TemplateSyncOverwriteTests(unittest.TestCase):
    def test_new_file_uses_retry_copy(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            (source / "template.xltx").write_bytes(b"new")
            copy = fs_retry.copy_file_with_retry

            with patch("file_sync.copy_file_with_retry", wraps=copy) as retry_copy:
                result = FileSync().sync_directories(source, target, confirm_overwrite=lambda *_: True)

            self.assertTrue(result["success"], result)
            retry_copy.assert_called_once_with(source / "template.xltx", target / "template.xltx")
            self.assertEqual((target / "template.xltx").read_bytes(), b"new")

    def test_bad_descriptor_uses_windows_fallback_after_confirmation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "OneDrive" / "Dokumente"
            source.mkdir()
            target.mkdir(parents=True)
            source_file = source / "Haushaltsbuch.xltx"
            target_file = target / source_file.name
            source_file.write_bytes(b"new")
            target_file.write_bytes(b"old")
            prompt = Mock(return_value=True)

            def robocopy(args, **kwargs):
                pathlib.Path(args[2], args[3]).write_bytes(source_file.read_bytes())
                return types.SimpleNamespace(returncode=1, stdout="", stderr="")

            with (
                patch.object(fs_retry.shutil, "copy2", side_effect=OSError(errno.EBADF, "Bad file descriptor")),
                patch.object(fs_retry.sys, "platform", "win32"),
                patch.object(fs_retry.subprocess, "run", side_effect=robocopy) as run_robocopy,
            ):
                result = FileSync().sync_directories(source, target, confirm_overwrite=prompt)

            self.assertTrue(result["success"], result)
            self.assertEqual(target_file.read_bytes(), b"new")
            prompt.assert_called_once_with(source_file, target_file)
            run_robocopy.assert_called_once()

    def test_failed_fallback_is_reported_without_retired_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "template.xltx").write_bytes(b"new")
            target_file = target / "template.xltx"
            target_file.write_bytes(b"old")

            with (
                patch.object(fs_retry.shutil, "copy2", side_effect=OSError(errno.EBADF, "Bad file descriptor")),
                patch.object(fs_retry.sys, "platform", "win32"),
                patch.object(fs_retry.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stdout="", stderr="")),
                patch.object(fs_retry.time, "sleep"),
            ):
                result = FileSync().sync_directories(source, target, confirm_overwrite=lambda *_: True)

            self.assertFalse(result["success"])
            self.assertIn("template.xltx", result["error"])
            self.assertEqual(target_file.read_bytes(), b"old")

    def test_retries_transient_comparison_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "template.xltx").write_bytes(b"same")
            (target / "template.xltx").write_bytes(b"same")
            sync = FileSync()
            with (
                patch.object(sync, "_files_have_same_content", side_effect=[OSError(errno.EBADF, "Bad file descriptor"), True]) as mock_compare,
                patch.object(fs_retry.time, "sleep"),
            ):
                result = sync.sync_directories(source, target, confirm_overwrite=lambda *_: True)
            self.assertTrue(result["success"], result)
            self.assertEqual(mock_compare.call_count, 2)

    def test_prompts_for_same_size_content_changes_and_respects_no(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "template.dotx").write_bytes(b"new")
            target_file = target / "template.dotx"
            target_file.write_bytes(b"old")
            prompts = []

            result = FileSync().sync_directories(
                source,
                target,
                confirm_overwrite=lambda source_file, existing_file: prompts.append(
                    (source_file, existing_file)
                )
                or False,
            )
            target_contents = target_file.read_bytes()

        self.assertTrue(result["success"])
        self.assertEqual(len(prompts), 1)
        self.assertEqual(target_contents, b"old")
        self.assertEqual(result["skipped_files"], 1)

    def test_overwrites_different_size_file_after_yes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "template.dotx").write_bytes(b"updated template")
            target_file = target / "template.dotx"
            target_file.write_bytes(b"old")

            result = FileSync().sync_directories(
                source, target, confirm_overwrite=lambda *_: True
            )
            target_contents = target_file.read_bytes()

        self.assertTrue(result["success"])
        self.assertEqual(target_contents, b"updated template")
        self.assertEqual(result["copied_files"], 1)

    def test_identical_existing_file_does_not_prompt(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "source"
            target = root / "target"
            source.mkdir()
            target.mkdir()
            (source / "template.dotx").write_bytes(b"same")
            (target / "template.dotx").write_bytes(b"same")
            prompt = Mock(return_value=True)

            result = FileSync().sync_directories(
                source, target, confirm_overwrite=prompt
            )

        self.assertTrue(result["success"])
        prompt.assert_not_called()
        self.assertEqual(result["skipped_files"], 1)


class RetiredTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = pathlib.Path(self.temp.name)
        self.source = root / "Datei-Vorlagen"
        self.updates = root / "Aktualisierungen"
        self.target = root / "Ziel"
        for directory in (self.source, self.updates, self.target):
            directory.mkdir()
        self.sync = FileSync()

    def write(self, root, relative, content):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def run_sync(self, confirm_delete=None):
        return self.sync.sync_directories(
            self.source, self.target, use_robocopy=False,
            updates_path=self.updates, confirm_delete=confirm_delete,
        )

    def test_deletes_only_identical_matching_path_and_is_repeatable(self):
        marker = self.write(self.updates, "nested/alt.dotx", b"old")
        old = self.write(self.target, "nested/alt.dotx", b"old")
        unrelated = self.write(self.target, "other/alt.dotx", b"old")
        self.write(self.updates, ".gitkeep", b"")
        placeholder_target = self.write(self.target, ".gitkeep", b"")
        prompt = Mock()

        result = self.run_sync(prompt)
        self.assertTrue(result["success"])
        self.assertEqual(result["deleted_files"], 1)
        self.assertFalse(old.exists())
        self.assertTrue(old.parent.is_dir())
        self.assertTrue(unrelated.exists())
        self.assertTrue(marker.exists())
        self.assertTrue(placeholder_target.exists())
        prompt.assert_not_called()
        self.assertTrue(self.run_sync(prompt)["success"])

    def test_changed_files_require_confirmation(self):
        marker = self.write(self.updates, "alt.dotx", b"old")
        target = self.write(self.target, "alt.dotx", b"new")
        prompt = Mock(return_value=False)
        result = self.run_sync(prompt)
        self.assertTrue(result["success"])
        self.assertEqual(result["retained_files"], 1)
        self.assertEqual(target.read_bytes(), b"new")
        prompt.assert_called_once_with(marker, target)

        self.assertTrue(self.run_sync()["success"])
        self.assertTrue(target.exists())
        self.assertTrue(self.run_sync(lambda *_: True)["success"])
        self.assertFalse(target.exists())

    def test_flat_marker_matches_all_nested_files_and_prompts_for_changes(self):
        marker = self.write(self.updates, "Lieferverzug DBK.dotx", b"original")
        first = self.write(self.target, "Firma/Schriftverkehr/Lieferverzug DBK.dotx", b"original")
        second = self.write(self.target, "andere/LIEFERVERZUG DBK.DOTX", b"changed")
        third = self.write(self.target, "Lieferverzug DBK.dotx", b"original")
        other = self.write(self.target, "Firma/unrelated.dotx", b"original")
        prompt = Mock(return_value=False)

        result = self.run_sync(prompt)

        self.assertTrue(result["success"])
        self.assertEqual(result["deleted_files"], 2)
        self.assertEqual(result["retained_files"], 1)
        self.assertFalse(first.exists())
        self.assertFalse(third.exists())
        self.assertTrue(second.exists())
        self.assertTrue(other.exists())
        prompt.assert_called_once_with(marker, second)
        self.assertTrue(self.run_sync(lambda *_: True)["success"])
        self.assertFalse(second.exists())

    def test_flat_marker_conflicting_with_nested_active_template_fails(self):
        self.write(self.updates, "alt.dotx", b"old")
        self.write(self.source, "folder/ALT.DOTX", b"old")
        target = self.write(self.target, "other/alt.dotx", b"old")
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertIn("gleichzeitig", result["error"])
        self.assertTrue(target.exists())

    def test_overlapping_global_and_path_specific_markers_are_rejected(self):
        self.write(self.updates, "alt.dotx", b"old")
        self.write(self.updates, "folder/alt.dotx", b"old")
        target = self.write(self.target, "folder/alt.dotx", b"old")
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertIn("Mehrdeutig", result["error"])
        self.assertTrue(target.exists())

    def test_flat_marker_skips_linked_directories(self):
        self.write(self.updates, "alt.dotx", b"old")
        outside = self.write(self.target.parent, "outside/alt.dotx", b"old")
        try:
            (self.target / "linked").symlink_to(outside.parent, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symbolische Links nicht verfügbar: {exc}")
        result = self.run_sync()
        self.assertTrue(result["success"])
        self.assertTrue(outside.exists())

    def test_conflicting_active_template_fails_before_copy_or_delete(self):
        self.write(self.updates, "alt.dotx", b"old")
        target = self.write(self.target, "alt.dotx", b"old")
        self.write(self.source, "alt.dotx", b"new")
        self.write(self.source, "new.dotx", b"new")

        result = self.run_sync()

        self.assertFalse(result["success"])
        self.assertIn("gleichzeitig", result["error"])
        self.assertTrue(target.exists())
        self.assertFalse((self.target / "new.dotx").exists())

    def test_failed_or_incomplete_copy_does_not_delete(self):
        self.write(self.updates, "alt.dotx", b"old")
        target = self.write(self.target, "alt.dotx", b"old")
        for sync_result in (
            {"success": False, "error": "copy failed"},
            {"success": True, "message": "copy", "errors": ["copy failed"]},
        ):
            with self.subTest(sync_result=sync_result), patch.object(
                self.sync, "_sync_with_python", return_value=sync_result
            ):
                result = self.run_sync()
                self.assertFalse(result["success"])
                self.assertTrue(target.exists())

    def test_delete_error_is_reported(self):
        self.write(self.updates, "alt.dotx", b"old")
        self.write(self.target, "alt.dotx", b"old")
        with patch("file_sync.retry_on_oserror", side_effect=[
            None, PermissionError("Zugriff verweigert")
        ]):
            result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertIn("Zugriff verweigert", result["error"])

    def test_symlink_cannot_delete_outside_target(self):
        self.write(self.updates, "nested/alt.dotx", b"old")
        outside = self.write(self.target.parent, "outside/alt.dotx", b"old")
        try:
            (self.target / "nested").symlink_to(outside.parent, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symbolische Links nicht verfügbar: {exc}")

        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertTrue(outside.exists())

    def test_directory_at_retired_path_is_not_deleted(self):
        self.write(self.updates, "alt.dotx", b"old")
        (self.target / "alt.dotx").mkdir()
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertTrue((self.target / "alt.dotx").is_dir())

    def test_symbolic_link_in_updates_is_rejected(self):
        outside = self.write(self.target.parent, "outside/alt.dotx", b"old")
        try:
            (self.updates / "nested").symlink_to(outside.parent, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symbolische Links nicht verfügbar: {exc}")
        result = self.run_sync()
        self.assertFalse(result["success"])
        self.assertTrue(outside.exists())

    def test_retired_files_also_apply_after_robocopy(self):
        self.write(self.updates, "alt.dotx", b"old")
        target = self.write(self.target, "alt.dotx", b"old")
        with patch.object(self.sync, "_is_robocopy_available", return_value=True), patch.object(
            self.sync, "_sync_with_robocopy", return_value={"success": True, "message": "ok"}
        ):
            result = self.sync.sync_directories(
                self.source, self.target, updates_path=self.updates
            )
        self.assertTrue(result["success"])
        self.assertFalse(target.exists())


class AblageCopyTests(unittest.TestCase):
    def test_creates_missing_destination_parent_directories(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "Ablage"
            (source / "Lernbereiche").mkdir(parents=True)
            (source / "Lernbereiche" / "Aufgabe.docx").write_text("copy")
            target = root / "OneDrive" / "Dokumente"

            result = FileSync().copy_directory_contents(source, target)

            self.assertTrue(result["success"])
            self.assertEqual(
                (target / "Lernbereiche" / "Aufgabe.docx").read_text(),
                "copy",
            )

    def test_retries_transient_copytree_errors(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "Ablage"
            (source / "Lernbereiche").mkdir(parents=True)
            (source / "Lernbereiche" / "Aufgabe.docx").write_text("copy")
            target = root / "Dokumente"
            original_copytree = shutil.copytree
            attempts = 0

            def flaky_copytree(*args, **kwargs):
                nonlocal attempts
                if pathlib.Path(args[0]) == source:
                    attempts += 1
                    if attempts == 1:
                        raise shutil.Error([("source", "target", "transient")])
                return original_copytree(*args, **kwargs)

            with patch("file_sync.shutil.copytree", side_effect=flaky_copytree):
                with patch("fs_retry.time.sleep"):
                    result = FileSync().copy_directory_contents(source, target)

            self.assertTrue(result["success"])
            self.assertEqual(attempts, 2)
            self.assertTrue((target / "Lernbereiche" / "Aufgabe.docx").is_file())

    def test_copies_folder_contents_and_excludes_readme_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = pathlib.Path(temp_dir)
            source = root / "Ablage"
            (source / "Lernbereiche" / "Unterordner").mkdir(parents=True)
            (source / "readme.md").mkdir(parents=True)
            (source / "readme.md" / "keep.txt").write_text("copy")
            (source / "Lernbereiche" / "readme.md").write_text("skip")
            (source / "Lernbereiche" / "Unterordner" / "README.MD").write_text("skip")
            (source / "Lernbereiche" / "Unterordner" / "Aufgabe.docx").write_text("copy")
            target = root / "Ziel"

            result = FileSync().copy_directory_contents(source, target)

            self.assertTrue(result["success"])
            self.assertTrue((target / "Lernbereiche" / "Unterordner" / "Aufgabe.docx").is_file())
            self.assertTrue((target / "Lernbereiche" / "Unterordner").is_dir())
            self.assertTrue((target / "readme.md" / "keep.txt").is_file())
            self.assertFalse((target / "Lernbereiche" / "readme.md").exists())
            self.assertFalse((target / "Lernbereiche" / "Unterordner" / "README.MD").exists())

    def test_rejects_target_inside_source(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = pathlib.Path(temp_dir) / "Ablage"
            source.mkdir()

            result = FileSync().copy_directory_contents(source, source / "Ziel")

        self.assertFalse(result["success"])


if __name__ == "__main__":
    unittest.main()
