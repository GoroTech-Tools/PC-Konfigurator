import pathlib
import shutil
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from file_sync import FileSync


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
