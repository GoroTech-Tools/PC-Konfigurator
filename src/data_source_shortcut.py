"""Verknüpfung zur gemeinsamen Serienbrief-Datenquelle einrichten."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from shortcut_helper import save_shortcut
from user_paths import get_documents_directory


def sync_contact_data_shortcut(templates_dir: Path) -> dict:
    """Erstellt bzw. aktualisiert die Verknüpfung im persönlichen Datenquellenordner."""
    try:
        if sys.platform != "win32":
            raise OSError("Die Datenquellen-Verknüpfung kann nur unter Windows erstellt werden.")

        target = (
            Path(templates_dir) / "Duisdorfer BüroKonzept KG"
            / "Datenquellen" / "Kontaktdaten DBK.xlsx"
        ).resolve()
        if not target.is_file():
            raise FileNotFoundError(f"Datenquelle nicht gefunden: {target}")

        documents = get_documents_directory()
        german_folder = documents / "Meine Datenquellen"
        english_folder = documents / "My Data Sources"
        if german_folder.is_dir():
            folder = german_folder
        elif english_folder.is_dir():
            folder = english_folder
        else:
            folder = german_folder
        folder.mkdir(parents=True, exist_ok=True)

        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        try:
            shortcut_shell = win32com.client.Dispatch("WScript.Shell")
            saved, save_error = save_shortcut(
                shortcut_shell,
                folder / "Kontaktdaten DBK.lnk",
                target,
                target.parent,
            )
            if not saved:
                raise OSError(save_error or "Verknüpfung konnte nicht gespeichert werden.")
        finally:
            pythoncom.CoUninitialize()

        return {"success": True}
    except Exception as exc:
        logging.getLogger(__name__).error(
            "Datenquellen-Verknüpfung konnte nicht eingerichtet werden: %s", exc, exc_info=True
        )
        return {"success": False, "error": str(exc)}
