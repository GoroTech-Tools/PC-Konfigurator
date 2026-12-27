"""Hilfsfunktionen zum robusten Speichern von Windows-Verknüpfungen."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path


def save_shortcut(
    shortcut_shell,
    destination: str | Path,
    target: str | Path,
    working_directory: str | Path | None = None,
) -> tuple[bool, str | None]:
    """Speichert eine Verknüpfung lokal und überträgt sie erst danach in das Ziel."""
    destination = Path(destination)
    target = Path(target)
    working_directory = Path(working_directory) if working_directory is not None else target.parent

    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
        shortcut = shortcut_shell.CreateShortcut(str(destination))
        shortcut.TargetPath = str(target)
        shortcut.WorkingDirectory = str(working_directory)
        shortcut.Save()
        return True, None
    except Exception as direct_error:
        try:
            with tempfile.TemporaryDirectory(prefix="pcconfig-shortcut-") as temp_dir:
                temp_path = Path(temp_dir) / destination.name
                shortcut = shortcut_shell.CreateShortcut(str(temp_path))
                shortcut.TargetPath = str(target)
                shortcut.WorkingDirectory = str(working_directory)
                shortcut.Save()

                if not temp_path.is_file():
                    raise OSError("Temporare Verknuepfung wurde nicht erstellt.")

                try:
                    os.replace(temp_path, destination)
                except Exception:
                    shutil.copy2(temp_path, destination)

            return True, None
        except Exception as fallback_error:
            return False, f"{direct_error}; Fallback fehlgeschlagen: {fallback_error}"
