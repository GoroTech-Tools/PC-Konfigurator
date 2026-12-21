# Dokumentation – PC-Konfigurator

Das [aktuelle GitHub-Release](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/latest)
enthält den Download und die zugehörigen Release Notes. Diese Dokumentation
beschreibt den Quellstand des jeweiligen Branches.

Diese Dokumentation ist zielgruppenspezifisch aufgebaut:

- **[MERKBLATT PC-KONFIGURATOR.PDF](./Merkblatt%20PC-Konfigurator.pdf)** – Download, Vorbereitung und erster Start im einfachen Modus
- **[DOKUMENTATION_ANWENDER.md](./DOKUMENTATION_ANWENDER.md)**  
  Bedienung, Voraussetzungen, Schritt-für-Schritt-Anleitung, Fehlerbehebung
- **[DOKUMENTATION_TECHNIK.md](./DOKUMENTATION_TECHNIK.md)**  
  Architektur, Build/Release, CI/CD, Wartung und technische Details
- **[DOKUMENTATION_DIAGRAMME.md](./diagramme/DOKUMENTATION_DIAGRAMME.md)**
  Übersicht der ausgelagerten Mermaid-Quellen

## Empfohlener Einstieg

1. Für Benutzer:innen: `DOKUMENTATION_ANWENDER.md`
2. Für Entwickler:innen/Admins: zusätzlich `DOKUMENTATION_TECHNIK.md`

## Aktueller Funktionsumfang

Dokumentationsstand: 21.12.2026

Der aktuelle Quellstand umfasst die Konfiguration und Wartung der folgenden
Bereiche:

- Datei-Vorlagen werden bei jedem Lauf im Update-Modus abgeglichen: Neuere
  Quelldateien können ältere Zieldateien überschreiben.
- Im erweiterten Modus lassen sich Datei-Vorlagen nach Bestätigung zurücksetzen.
  Eigene oder geänderte Vorlagen können dabei unwiderruflich verloren gehen.
- Optional wird ein Ablagesystem am gewählten Ziel bereitgestellt.
- Der Konfiguration-Tab gruppiert Einstellungen und zeigt eine Zusammenfassung;
  bei Auswahl von „Dokumente“ ist die Laufwerksauswahl deaktiviert.
- Dateisystem-Operationen auf OneDrive-Zielordnern (Edge-/Signatur-Backup,
  Datei-Vorlagen-Synchronisation) sind jetzt robust gegen kurzzeitige
  OneDrive-Sync-Races (automatische Wiederholung mit steigender Wartezeit).
- Fehlermeldungen bei blockiertem Dateizugriff enthalten jetzt einen Hinweis
  auf mögliche Ursachen (z. B. Kontrollierter Ordnerzugriff von Windows-Sicherheit).
- Explorer-Neustart in der GUI wurde für verzögerte Shell-Reinitialisierung gehärtet (Taskleisten-Sichtbarkeitsprüfung + Recovery-Fallback).
- Bekannte Einschränkung dokumentiert: Moderne Outlook-Compose-Oberfläche kann lokale Standardfont-Vorgaben trotz Registry-/Template-Konfiguration teilweise übersteuern.
- Outlook classic/Outlook 2024 LTSC erhält Schriftart und -größe zusätzlich über `Common\MailSettings`, `Outlook\Options` und einen Theme-synchronisierten `NormalEmail.dotm`-Patch.
- Office-Konfiguration nutzt standardmäßig den robusten Registry/XML-Pfad; COM-Synchronisierung ist nur noch optional.
- Edge-Profile und Outlook-Signaturen werden getrennt gesichert; die Option ist
  standardmäßig deaktiviert und wird im erweiterten Modus aktiviert.
- Der Dokumente-Zielpfad berücksichtigt OneDrive-Umleitungen und verwendet ohne Umleitung den deutschen Ordner `Dokumente`.
- Der vollständige Lauf verlangt vor dem Start eine Bestätigung, dass Edge und die Office-Anwendungen beendet wurden.
- Der Desktop-Ordner bleibt beim Anwenden der Windows-Einstellungen im Explorer-Schnellzugriff angeheftet; OneDrive-Umleitungen werden berücksichtigt.
- Startmenü- und Kontextmenü-Modus werden benutzerbezogen gespeichert und über
  einen Benutzer-Autostart-Guard bei Anmeldung angewendet.
- Der Explorer-Neustart prüft die Taskleisten-Initialisierung und versucht bei
  Verzögerungen zusätzliche Wiederherstellungsvarianten.
- Weitere angeheftete Ordner werden aus der Ablage gesichert und wiederhergestellt.
- Eine Zusammenfassung vor dem Ausführungs-Tab zeigt Speicherort, Ablage,
  Windows-Einstellungen und Office-/Wartungsoptionen.

## Projektkontext

`PC-Konfigurator` ist eine portable Windows-Anwendung zur automatisierten
Konfiguration von Office, Windows-Einstellungen, Vorlagen und Schriftarten.

- GUI/Anwendungslogik: `src/main.py`
- Sichere Template-Verarbeitung: `src/safe_template_processor.py`
- Build/Release: `build.ps1`, `setup.ps1`, `src/publish_release.ps1`
