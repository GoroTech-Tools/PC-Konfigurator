"""Explorer-Schnellzugriff konfigurieren."""

from __future__ import annotations

import hashlib
import ntpath
import sys
from pathlib import Path

from shortcut_helper import save_shortcut
from user_paths import get_desktop_directory

_QUICK_ACCESS_NAMESPACE = "shell:::{679f85cb-0220-4080-b29b-5540cc05aab6}"


def sync_custom_quick_access(backup_directory: str | Path) -> tuple[bool, str | None]:
    """Sichert angeheftete Ordner und stellt fehlende Einträge aus der Ablage wieder her."""
    if sys.platform != "win32":
        return False, "Diese Funktion ist nur unter Windows verfügbar."

    backup_directory = Path(backup_directory)
    try:
        backup_directory.mkdir(parents=True, exist_ok=True)
    except Exception as exc:
        return False, str(exc)

    pythoncom = None
    initialized = False
    try:
        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        initialized = True
        shell = win32com.client.Dispatch("Shell.Application")
        quick_access = shell.Namespace(_QUICK_ACCESS_NAMESPACE)
        if quick_access is None:
            return False, "Der Schnellzugriff kann nicht überprüft werden."

        desktop_path = ntpath.normcase(ntpath.normpath(str(get_desktop_directory())))
        pinned_paths = {}
        for item in quick_access.Items():
            try:
                item_path = str(item.Path)
                normalized_path = ntpath.normcase(ntpath.normpath(item_path))
                if normalized_path != desktop_path and Path(item_path).is_dir():
                    pinned_paths[normalized_path] = Path(item_path)
            except Exception:
                continue

        shortcut_shell = win32com.client.Dispatch("WScript.Shell")
        for normalized_path, item_path in pinned_paths.items():
            digest = hashlib.sha256(normalized_path.encode("utf-8")).hexdigest()[:12]
            shortcut_path = backup_directory / f"{item_path.name or 'Ordner'}-{digest}.lnk"
            saved, save_error = save_shortcut(
                shortcut_shell,
                shortcut_path,
                item_path,
                item_path,
            )
            if not saved:
                return False, save_error

        desired_paths = dict(pinned_paths)
        for entry in backup_directory.iterdir():
            target_path = None
            if entry.is_dir():
                target_path = entry
            elif entry.suffix.casefold() == ".lnk":
                try:
                    target_path = shortcut_shell.CreateShortcut(str(entry)).TargetPath
                except Exception:
                    continue
            if not target_path:
                continue
            target_path = Path(target_path)
            if not target_path.is_dir():
                continue
            normalized_path = ntpath.normcase(ntpath.normpath(str(target_path)))
            if normalized_path != desktop_path:
                desired_paths[normalized_path] = target_path

        for normalized_path, target_path in desired_paths.items():
            if normalized_path in pinned_paths:
                continue
            folder = shell.Namespace(str(target_path))
            if folder is not None:
                folder.Self.InvokeVerb("pintohome")

        return True, None
    except Exception as exc:
        return False, str(exc)
    finally:
        if initialized and pythoncom is not None:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass


def pin_desktop_to_quick_access() -> tuple[bool, str | None]:
    """Heftet den Desktop-Ordner des aktuellen Benutzers an den Schnellzugriff."""
    if sys.platform != "win32":
        return False, "Diese Funktion ist nur unter Windows verfügbar."

    desktop = get_desktop_directory()
    if not desktop.is_dir():
        return False, f"Der Desktop-Ordner wurde nicht gefunden: {desktop}"

    pythoncom = None
    initialized = False
    try:
        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        initialized = True
        shell = win32com.client.Dispatch("Shell.Application")
        folder = shell.Namespace(str(desktop))
        if folder is None:
            return False, f"Der Desktop-Ordner kann nicht geöffnet werden: {desktop}"

        quick_access = shell.Namespace(_QUICK_ACCESS_NAMESPACE)
        if quick_access is None:
            return False, "Der Schnellzugriff kann nicht überprüft werden."
        desktop_path = ntpath.normcase(ntpath.normpath(str(desktop)))
        already_pinned = any(
            ntpath.normcase(ntpath.normpath(str(item.Path))) == desktop_path
            for item in quick_access.Items()
        )
        if not already_pinned:
            folder.Self.InvokeVerb("pintohome")
        return True, None
    except Exception as exc:
        return False, str(exc)
    finally:
        if initialized and pythoncom is not None:
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass
