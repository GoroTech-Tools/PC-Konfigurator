"""
Datei-Synchronisation Module
============================

Synchronisiert Datei-Vorlagen zwischen Quell- und Zielverzeichnis.
Portiert aus dem ursprünglichen PowerShell-Skript (robocopy-Funktionalität).
"""

import os
import shutil
import logging
import stat
from pathlib import Path
import subprocess
import threading
from datetime import datetime

from security_hints import describe_filesystem_error
from fs_retry import copy_file_with_retry, retry_on_oserror


class FileSync:
    """Klasse zur Synchronisation von Dateien und Verzeichnissen"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.cancel_sync = False
        
        # Ausgeschlossene Dateien und Verzeichnisse (wie im PowerShell-Skript)
        self.exclude_files = [
            "Thumbs.db",
            "Muell.txt",
            ".DS_Store",
            "desktop.ini"
        ]
        
        self.exclude_directories = [
            ".git",
            ".svn",
            "__pycache__",
            "node_modules",
            ".tmp",
            "Temp"
        ]
    
    def sync_directories(
        self, source_path, target_path, use_robocopy=True, confirm_overwrite=None,
        updates_path=None, confirm_delete=None,
    ):
        """Verzeichnisse synchronisieren"""
        try:
            self.cancel_sync = False
            source_path = Path(source_path)
            target_path = Path(target_path)
            
            self.logger.info(f"Synchronisation gestartet: {source_path} -> {target_path}")
            
            # Quellverzeichnis prüfen
            if not source_path.exists():
                return {"success": False, "error": f"Quellverzeichnis nicht gefunden: {source_path}"}

            retired_files = self._retired_template_files(source_path, updates_path)
            self.logger.info(
                "Löschvorgaben aus %s: %d Datei(en)", updates_path, len(retired_files)
            )

            # Zielverzeichnis erstellen falls nicht vorhanden
            retry_on_oserror(lambda: target_path.mkdir(parents=True, exist_ok=True))
            
            # Robocopy unterstützt keine dateiweise Rückfrage bei geänderten Dateien.
            if (
                confirm_overwrite is None
                and use_robocopy
                and self._is_robocopy_available()
            ):
                result = self._sync_with_robocopy(source_path, target_path)
            else:
                result = self._sync_with_python(
                    source_path, target_path, confirm_overwrite=confirm_overwrite
                )

            if result.get("success") and result.get("errors"):
                prefix = (
                    "Löschvorgaben nicht ausgeführt, da beim Kopieren Fehler auftraten: "
                    if retired_files else "Datei-Synchronisation unvollständig: "
                )
                return {
                    "success": False,
                    "error": prefix + "; ".join(result["errors"]),
                }
            if result.get("success") and retired_files:
                deletion = self._delete_retired_templates(
                    target_path, retired_files, confirm_delete
                )
                result.update(deletion)
                result["message"] += (
                    f"; {deletion['deleted_files']} veraltete Dateien gelöscht, "
                    f"{deletion['retained_files']} beibehalten"
                )
            return result

        except Exception as e:
            self.logger.error(f"Fehler bei Verzeichnis-Synchronisation: {e}")
            error_text = describe_filesystem_error(e) if isinstance(e, OSError) else str(e)
            return {"success": False, "error": error_text}

    def _retired_template_files(self, source_path, updates_path):
        """Ermittelt Löschvorgaben und erkennt widersprüchliche Vorlagen."""
        if updates_path is None:
            return []
        updates_path = Path(updates_path)
        try:
            updates_path.lstat()
        except FileNotFoundError:
            return []
        if not updates_path.is_dir() or updates_path.is_symlink() or updates_path.is_junction():
            raise ValueError(f"Ungültiges Aktualisierungsverzeichnis: {updates_path}")

        def raise_walk_error(error):
            raise error

        files = []
        for root, dirs, names in os.walk(updates_path, followlinks=False, onerror=raise_walk_error):
            root = Path(root)
            for name in dirs:
                directory = root / name
                if (
                    directory.is_symlink()
                    or directory.is_junction()
                    or not directory.resolve().is_relative_to(updates_path.resolve())
                ):
                    raise ValueError(f"Ungültiger Verzeichniseintrag: {directory}")
            for name in names:
                marker = root / name
                relative = marker.relative_to(updates_path)
                if relative == Path(".gitkeep"):
                    continue
                if marker.is_symlink() or not marker.is_file():
                    raise ValueError(f"Ungültige Löschvorgabe: {marker}")
                try:
                    (source_path / relative).lstat()
                except FileNotFoundError:
                    pass
                else:
                    raise ValueError(f"Vorlage und Löschvorgabe existieren gleichzeitig: {relative}")
                files.append((relative, marker))

        flat_list = [relative.name.casefold() for relative, _ in files if len(relative.parts) == 1]
        flat_names = set(flat_list)
        if len(flat_names) != len(flat_list):
            raise ValueError("Mehrdeutige Löschvorgaben mit gleichem Dateinamen")
        for relative, _ in files:
            if len(relative.parts) > 1 and relative.name.casefold() in flat_names:
                raise ValueError(f"Mehrdeutige Löschvorgaben für Dateiname: {relative.name}")
        if flat_names:
            for root, _, names in os.walk(source_path, onerror=raise_walk_error):
                for name in names:
                    if name.casefold() in flat_names:
                        raise ValueError(
                            "Vorlage und Löschvorgabe existieren gleichzeitig: "
                            f"{(Path(root) / name).relative_to(source_path)}"
                        )
        return files

    def _delete_retired_templates(self, target_path, retired_files, confirm_delete):
        deleted = retained = 0
        target_root = target_path.resolve()
        flat = {
            relative.name.casefold(): marker
            for relative, marker in retired_files if len(relative.parts) == 1
        }
        targets = [
            (relative, marker)
            for relative, marker in retired_files if len(relative.parts) > 1
        ]
        if flat:
            def raise_walk_error(error):
                raise error

            for root, dirs, names in os.walk(target_path, followlinks=False, onerror=raise_walk_error):
                root = Path(root)
                for name in dirs[:]:
                    directory = root / name
                    if directory.is_symlink() or directory.is_junction():
                        self.logger.warning("Verknüpftes Zielverzeichnis übersprungen: %s", directory)
                        dirs.remove(name)
                    elif name.casefold() in flat:
                        targets.append((directory.relative_to(target_path), flat[name.casefold()]))
                for name in names:
                    marker = flat.get(name.casefold())
                    if marker is not None:
                        targets.append(((root / name).relative_to(target_path), marker))
        for relative, marker in targets:
            if self.cancel_sync:
                raise RuntimeError("Synchronisation abgebrochen")
            target_file = target_path / relative
            if not target_file.resolve().is_relative_to(target_root):
                raise ValueError(f"Löschziel liegt außerhalb des Zielverzeichnisses: {relative}")
            for i in range(1, len(relative.parts) + 1):
                component = target_path / Path(*relative.parts[:i])
                if component.is_symlink() or component.is_junction():
                    raise ValueError(f"Verknüpfung im Löschziel: {relative}")
            try:
                target_stat = target_file.lstat()
            except FileNotFoundError:
                continue
            if not stat.S_ISREG(target_stat.st_mode):
                raise ValueError(f"Löschziel ist keine Datei: {relative}")
            if not self._files_have_same_content(marker, target_file):
                if confirm_delete is None or not confirm_delete(marker, target_file):
                    retained += 1
                    self.logger.info("Geänderte Datei beibehalten: %s", relative)
                    continue
            retry_on_oserror(lambda: target_file.unlink(missing_ok=True))
            deleted += 1
            self.logger.info("Veraltete Datei gelöscht: %s", relative)
        return {"deleted_files": deleted, "retained_files": retained}

    def reset_directory_from_source(self, source_path, target_path):
        """Löscht das Zielverzeichnis vollständig und ersetzt es 1:1 durch die Quelle."""
        try:
            source_path = Path(source_path)
            target_path = Path(target_path)

            if not source_path.exists():
                return {"success": False, "error": f"Quellverzeichnis nicht gefunden: {source_path}"}

            self.logger.info(f"Datei-Vorlagen-Reset gestartet: {target_path} wird durch {source_path} ersetzt")

            if target_path.exists():
                shutil.rmtree(target_path)

            retry_on_oserror(lambda: target_path.parent.mkdir(parents=True, exist_ok=True))
            retry_on_oserror(lambda: shutil.copytree(source_path, target_path))

            self.logger.info(f"Datei-Vorlagen-Reset abgeschlossen: {target_path}")
            return {
                "success": True,
                "message": f"Datei-Vorlagen wurden zurückgesetzt und aus {source_path.name} neu übernommen.",
            }
        except Exception as e:
            self.logger.error(f"Fehler beim Datei-Vorlagen-Reset: {e}")
            error_text = describe_filesystem_error(e) if isinstance(e, OSError) else str(e)
            return {"success": False, "error": error_text}

    def copy_directory_contents(self, source_path, target_path):
        """Kopiert einen Verzeichnisbaum in ein Ziel und lässt readme.md-Dateien aus."""
        try:
            source_path = Path(source_path)
            target_path = Path(target_path)

            if not source_path.is_dir():
                return {"success": False, "error": f"Quellverzeichnis nicht gefunden: {source_path}"}

            source_resolved = source_path.resolve()
            target_resolved = target_path.resolve()
            try:
                target_resolved.relative_to(source_resolved)
            except ValueError:
                pass
            else:
                return {"success": False, "error": "Das Zielverzeichnis darf nicht innerhalb der Quelle liegen."}

            def ignore_readme(directory, names):
                return [
                    name
                    for name in names
                    if name.casefold() == "readme.md" and (Path(directory) / name).is_file()
                ]

            retry_on_oserror(
                lambda: target_path.parent.mkdir(parents=True, exist_ok=True)
            )
            retry_on_oserror(
                lambda: shutil.copytree(
                    source_path,
                    target_path,
                    dirs_exist_ok=True,
                    ignore=ignore_readme,
                )
            )
            return {"success": True, "message": f"Ablagesystem nach {target_path} kopiert."}
        except Exception as e:
            self.logger.error(f"Fehler beim Kopieren des Ablagesystems: {e}")
            error_text = describe_filesystem_error(e) if isinstance(e, OSError) else str(e)
            return {"success": False, "error": error_text}

    def cancel_synchronization(self):
        """Synchronisation abbrechen"""
        self.cancel_sync = True
        self.logger.info("Synchronisation-Abbruch angefordert")
    
    def _is_robocopy_available(self):
        """Prüfen, ob robocopy verfügbar ist"""
        try:
            subprocess.run(["robocopy", "/?"], capture_output=True, check=False)
            return True
        except FileNotFoundError:
            return False
    
    def _sync_with_robocopy(self, source_path, target_path):
        """Synchronisation mit robocopy (wie im PowerShell-Skript)"""
        try:
            self.logger.info("Verwende robocopy für Synchronisation")
            
            # Robocopy-Log-Verzeichnis
            runtime_root = os.environ.get("PCONFIG_RUNTIME_ROOT", "").strip()
            if runtime_root:
                log_dir = Path(runtime_root) / "logs" / "robocopy"
            else:
                log_dir = Path(__file__).parent.parent / "logs" / "robocopy"
            log_dir.mkdir(parents=True, exist_ok=True)
            
            # Log-Datei mit Zeitstempel
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_file = log_dir / f"robocopy_log_{timestamp}.log"
            
            # Ausgeschlossene Dateien für robocopy
            exclude_files_param = " ".join([f"\"{f}\"" for f in self.exclude_files])
            exclude_dirs_param = " ".join([f"\"{d}\"" for d in self.exclude_directories])
            
            # Robocopy-Kommando erstellen
            # /E = Alle Unterverzeichnisse einschließlich leere
            # /XO = Ältere Dateien ausschließen  
            # /MT:5 = Multi-Threading mit 5 Threads
            # /LOG = Log-Datei
            # /TEE = Output in Konsole und Log
            # /XF = Ausgeschlossene Dateien
            # /XD = Ausgeschlossene Verzeichnisse
            cmd = [
                "robocopy",
                str(source_path),
                str(target_path),
                "/E",           # Alle Unterverzeichnisse
                "/XO",          # Ältere Dateien überspringen
                "/MT:5",        # 5 Threads
                "/LOG:" + str(log_file),  # Log-Datei
                "/TEE",         # Output in Konsole und Log
                "/NP",          # Kein Progress-Prozentsatz
                "/NC",          # Keine Datei-Klassen
                "/NS",          # Keine Datei-Größen
                "/NFL"          # Keine Datei-Namen-Liste
            ]
            
            # Ausgeschlossene Dateien hinzufügen
            if self.exclude_files:
                cmd.extend(["/XF"] + self.exclude_files)
                
            # Ausgeschlossene Verzeichnisse hinzufügen
            if self.exclude_directories:
                cmd.extend(["/XD"] + self.exclude_directories)
            
            # Robocopy ausführen
            self.logger.info(f"Führe robocopy aus: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            
            # Robocopy Exit-Codes auswerten
            # 0 = Keine Dateien kopiert
            # 1 = Dateien erfolgreich kopiert
            # 2 = Zusätzliche Dateien/Verzeichnisse gefunden
            # 3 = 1 + 2
            # >=8 = Fehler
            if result.returncode < 8:
                self.logger.info(f"Robocopy abgeschlossen mit Exit-Code: {result.returncode}")
                self._clean_old_robocopy_logs(log_dir)

                missing_files = [
                    str(source_file.relative_to(source_path))
                    for source_file in source_path.rglob("*")
                    if source_file.is_file()
                    and not self._should_exclude_file(
                        source_file, source_file.relative_to(source_path)
                    )
                    and not (target_path / source_file.relative_to(source_path)).is_file()
                ]
                if missing_files:
                    preview = ", ".join(missing_files[:10])
                    if len(missing_files) > 10:
                        preview += f", ... ({len(missing_files) - 10} weitere)"
                    return {
                        "success": False,
                        "error": (
                            f"Robocopy war erfolgreich, aber {len(missing_files)} "
                            f"Quelldatei(en) fehlen im Ziel: {preview}"
                        ),
                        "log_file": str(log_file),
                        "exit_code": result.returncode,
                        "output": result.stdout
                    }
                
                return {
                    "success": True,
                    "message": "Datei-Synchronisation mit robocopy erfolgreich",
                    "log_file": str(log_file),
                    "exit_code": result.returncode,
                    "output": result.stdout
                }
            elif result.returncode == 0xC000013A:
                self.logger.warning(
                    "Robocopy wurde unterbrochen; verwende Python-Fallback"
                )
                fallback_result = self._sync_with_python(source_path, target_path)
                fallback_result["robocopy_exit_code"] = result.returncode
                return fallback_result
            else:
                self.logger.error(f"Robocopy fehlgeschlagen mit Exit-Code: {result.returncode}")
                return {
                    "success": False,
                    "error": f"Robocopy Fehler (Exit-Code {result.returncode}): {result.stderr}",
                    "output": result.stdout
                }
                
        except Exception as e:
            self.logger.error(f"Fehler bei robocopy-Synchronisation: {e}")
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _files_have_same_content(first_path, second_path):
        """Vergleicht Datei-Inhalte ohne Abhängigkeit von Zeitstempeln."""
        if first_path.stat().st_size != second_path.stat().st_size:
            return False

        with first_path.open("rb") as first_file, second_path.open("rb") as second_file:
            while True:
                first_chunk = first_file.read(1024 * 1024)
                second_chunk = second_file.read(1024 * 1024)
                if first_chunk != second_chunk:
                    return False
                if not first_chunk:
                    return True

    def _sync_with_python(self, source_path, target_path, confirm_overwrite=None):
        """Synchronisation mit Python (Fallback)"""
        try:
            self.logger.info("Verwende Python für Synchronisation")
            
            copied_files = 0
            skipped_files = 0
            errors = []
            
            # Alle Dateien im Quellverzeichnis durchlaufen
            for source_file in source_path.rglob("*"):
                if self.cancel_sync:
                    return {"success": False, "error": "Synchronisation abgebrochen"}
                
                # Überspringe Verzeichnisse
                if source_file.is_dir():
                    continue
                
                # Relativen Pfad berechnen
                rel_path = source_file.relative_to(source_path)
                target_file = target_path / rel_path
                
                # Ausgeschlossene Dateien/Verzeichnisse prüfen
                if self._should_exclude_file(source_file, rel_path):
                    continue
                
                try:
                    # Zielverzeichnis erstellen
                    target_file.parent.mkdir(parents=True, exist_ok=True)
                    
                    if not target_file.exists():
                        copy_file_with_retry(source_file, target_file)
                        copied_files += 1
                        self.logger.debug(f"Kopiert: {rel_path}")
                    elif not retry_on_oserror(
                        lambda: self._files_have_same_content(source_file, target_file)
                    ):
                        if confirm_overwrite is not None and confirm_overwrite(
                            source_file, target_file
                        ):
                            copy_file_with_retry(source_file, target_file)
                            copied_files += 1
                            self.logger.debug(f"Nach Bestätigung überschrieben: {rel_path}")
                        else:
                            skipped_files += 1
                            self.logger.info(
                                "Geänderte Datei nicht überschrieben: %s", rel_path
                            )
                    else:
                        skipped_files += 1
                        self.logger.debug(f"Übersprungen (Inhalt identisch): {rel_path}")
                        
                except Exception as e:
                    error_msg = f"Fehler beim Kopieren von {rel_path}: {e}"
                    self.logger.warning(error_msg)
                    errors.append(error_msg)
            
            self.logger.info(f"Python-Synchronisation abgeschlossen: {copied_files} kopiert, {skipped_files} übersprungen")
            
            return {
                "success": True,
                "message": (
                    f"Datei-Synchronisation erfolgreich: {copied_files} Dateien kopiert, "
                    f"{skipped_files} übersprungen"
                ),
                "copied_files": copied_files,
                "skipped_files": skipped_files,
                "errors": errors
            }
            
        except Exception as e:
            self.logger.error(f"Fehler bei Python-Synchronisation: {e}")
            return {"success": False, "error": str(e)}
    
    def _should_exclude_file(self, file_path, rel_path):
        """Prüfen, ob Datei ausgeschlossen werden soll"""
        # Dateiname prüfen
        if file_path.name in self.exclude_files:
            return True
            
        # Verzeichnisname in Pfad prüfen
        for part in rel_path.parts:
            if part in self.exclude_directories:
                return True
                
        # Versteckte Dateien (beginnen mit .)
        if file_path.name.startswith('.'):
            return True
            
        return False
    
    def _clean_old_robocopy_logs(self, log_dir, keep_count=3):
        """Alte robocopy-Logs bereinigen (nur die neuesten behalten)"""
        try:
            log_files = list(log_dir.glob("robocopy_log_*.log"))
            log_files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
            
            # Alte Logs löschen (nur die neuesten behalten)
            for log_file in log_files[keep_count:]:
                try:
                    log_file.unlink()
                    self.logger.debug(f"Alte robocopy-Log gelöscht: {log_file}")
                except Exception as e:
                    self.logger.warning(f"Fehler beim Löschen von {log_file}: {e}")
                    
        except Exception as e:
            self.logger.warning(f"Fehler bei Robocopy-Log-Bereinigung: {e}")
    
    def get_sync_statistics(self, source_path, target_path):
        """Synchronisations-Statistiken ermitteln"""
        try:
            source_path = Path(source_path)
            target_path = Path(target_path)
            
            if not source_path.exists():
                return {"error": "Quellverzeichnis existiert nicht"}
                
            source_files = []
            for file_path in source_path.rglob("*"):
                if file_path.is_file() and not self._should_exclude_file(file_path, file_path.relative_to(source_path)):
                    source_files.append(file_path)
            
            target_files = []
            if target_path.exists():
                for file_path in target_path.rglob("*"):
                    if file_path.is_file():
                        target_files.append(file_path)
            
            return {
                "source_file_count": len(source_files),
                "target_file_count": len(target_files),
                "source_size": sum(f.stat().st_size for f in source_files),
                "target_size": sum(f.stat().st_size for f in target_files) if target_files else 0,
                "source_path_exists": source_path.exists(),
                "target_path_exists": target_path.exists()
            }
            
        except Exception as e:
            self.logger.error(f"Fehler bei Statistik-Ermittlung: {e}")
            return {"error": str(e)}