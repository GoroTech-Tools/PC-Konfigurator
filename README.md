# PC-Konfigurator

Komplette portable Anwendung für Windows-PC-Konfiguration.

**[Aktuelles Release, Download und Release Notes](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/latest)**

GitHub zeigt auf der Projektstartseite dieses README aus dem Standard-Branch
`main`. Es beschreibt den aktuellen Quellstand; das neueste veröffentlichte
Build und seine Versionsnummer stehen unter dem Release-Link.

## Übersicht

Dies ist der PC-Konfigurator als portable Windows-Anwendung mit erweiterter
Windows-Systemkonfiguration, sicherer Template-Verarbeitung und einer festen
Auswahl unterstützter Schriftfamilien.

Die Anwendung konfiguriert automatisch Office-Programme, Windows-Einstellungen,
Office-Vorlagen und benutzerspezifische Schriftarten.

## Ablauf auf einen Blick

```mermaid
flowchart LR
  A[PC-Konfigurator starten] --> B[Start-Tab]
  B --> C[Weiter zu Konfiguration]
  C --> D[Einstellungen prüfen]
  D --> E[Weiter zu Ausführung]
  E --> F[Vollständige Konfiguration]
  E --> G[Nur Office<br/>nur Erweitert]
  F --> H[Ergebnis und Logs prüfen]
  G --> H
```

![Ablaufübersicht PC-Konfigurator](docs/diagramme/anwender_ablauf.svg)

_Mermaid-Quelle: `docs/diagramme/anwender_ablauf.mmd`_

## Hauptfunktionen

### Template-Verarbeitung

- Korruptionsfreie Verarbeitung aller drei Template-Typen:
  - `Normal.dotm` (Word-Standardvorlage)
  - `Mappe.xltx` (Excel-Arbeitsmappe)
  - `NormalEmail.dotm` (Outlook-E-Mail-Vorlage)
- `SafeTemplateProcessor` mit ZIP-Integritätsprüfung
- Backup-&-Restore-Mechanismus
- Automatische Font-Anpassung ohne Template-Beschädigung
- Benutzerbezogene Building-Blocks-Unterstützung für Word
- Manuelle Bearbeitung über **Tools → Building Blocks manuell bearbeiten**
- Datierte Sicherung der persönlichen `Building Blocks.dotx` vor dem Öffnen in Word

### Windows-System

- Taskleiste linksbündig ausrichten (Windows 11)
- Klassisches Kontextmenü aktivieren
- Taskleisten-Widgets ausblenden
- Suchfeld in der Taskleiste ausblenden
- Empfohlene Dateien im Startmenü, zuletzt verwendete Dateien im Datei-Explorer und Sprunglisten standardmäßig deaktivieren
- Anwendungen im Startmenü standardmäßig in Listenansicht darstellen
- Beim App-Start wird der gewünschte Startmenü-Modus automatisch gesetzt (Windows 11 oder optional klassisch als dauerhafter Fallback; Benutzerkontext, ohne Adminrechte)
- Zusätzlich wird eine externe Benutzer-Autostart-Variante hinterlegt (`%APPDATA%\\PC-Konfigurator\\startmenu-guard` + Eintrag im Startup-Ordner), damit der gewählte Modus auch ohne manuellen App-Start bei Anmeldung angewendet wird
- Der Desktop-Ordner des aktuellen Benutzers bleibt bei der Konfiguration im Explorer-Schnellzugriff angeheftet; Desktop-Umleitungen werden berücksichtigt

### Office-Konfiguration

- Word, Excel und Outlook automatisch konfigurieren
- Template-Management aus `data/Datei-Vorlagen/Sonstiges/Standards`
- Standard-Schriftarten sicher setzen
- Outlook classic einschließlich Outlook 2024 LTSC über Registry, MailSettings und synchronisierte `NormalEmail.dotm`-Theme-Schrift setzen
- Entwicklertools und Benutzeroberfläche optimieren
- Zentrale Word-Autokorrektur-Optionen per Registry deaktivieren:
  - Zwei Großbuchstaben am Wortanfang korrigieren
  - Jeden Satz mit einem Großbuchstaben beginnen
  - Automatische Aufzählung
  - Automatische Nummerierung
  - Ersten Buchstaben groß schreiben

Für Word werden außerdem die erweiterten Einfügevorgaben gesetzt:

- innerhalb desselben Dokuments: ursprüngliche Formatierung beibehalten
- zwischen zwei Dokumenten: Formatierung zusammenführen
- bei abweichenden Formatvorlagen: Zielformatvorlagen verwenden
- aus anderen Programmen: nur den Text übernehmen

Die gewählte Word-Schriftart und -größe wird bei den Absatzformatvorlagen
`Standard` und `Kein Leerraum` gesetzt. Andere Formatvorlagen wie Überschriften
oder Titel bleiben unverändert.

### Edge-Profile und E-Mail-Signaturen

- Die Sicherung und Wiederherstellung von Microsoft-Edge-Profilen und
  Outlook-Signaturen ist optional und standardmäßig deaktiviert. Im erweiterten
  Modus kann **„Edge-Profile synchronisieren“** aktiviert werden.
- Bei aktivierter Option werden Edge-Profile ZIP-komprimiert im gewählten
  `Datei-Vorlagen\Sonstiges\Edge-Profile.zip` gesichert. Eine zuvor vorhandene
  unkomprimierte Sicherung wird nach dem ersten ZIP-Backup automatisch entfernt.
- Outlook-Signaturen werden getrennt im Ordner
  `Datei-Vorlagen\Sonstiges\E-Mail-Signaturen` gesichert.
- Vorhandene Backups werden bei aktivierter Option beim nächsten Lauf
  wiederhergestellt; vorhandene lokale Signaturen werden dabei nicht überschrieben.
- Dateisystem-Operationen auf dem Zielordner werden bei transienten Fehlern
    (z. B. während OneDrive aktiv synchronisiert) automatisch mit steigender
    Wartezeit bis zu ca. 15–20 Sekunden wiederholt, bevor ein Fehler gemeldet wird.

### Datei-Vorlagen-Bibliothek

- Bei jedem Lauf wird die mitgelieferte Vorlagenbibliothek (`data/Datei-Vorlagen`)
  automatisch mit dem Zielordner abgeglichen. Fehlende und gegenüber dem Ziel
  neuere Quelldateien werden kopiert; neuere Zieldateien bleiben erhalten.
- Die persönliche Word-Datei `Building Blocks.dotx` wird zusätzlich nach
  `Datei-Vorlagen\Sonstiges\Building Blocks\Building Blocks.dotx` gesichert.
  Vor dem manuellen Editor-Aufruf gewinnt die jeweils neuere Datei; eine neuere
  Sicherung wird automatisch nach `%APPDATA%` zurückgespielt.
- Wenn der Office-Preclose aktiviert ist, werden Word, Excel und Outlook bereits
  vor dieser Synchronisation beendet. Ein persönliches Building-Blocks-Backup
  bleibt optional; ein vorübergehender Lesefehler verhindert nicht die übrige
  Vorlagen- und Office-Konfiguration.
- Während einer laufenden Konfiguration kann kein zweiter Konfigurationslauf
  gestartet werden, damit persönliche Office-Dateien nicht parallel gelesen
  oder geändert werden.
- Optional kann ein Ablagesystem aus `data/Ablage` am gewählten Ziel bereitgestellt werden.
- Im erweiterten Modus kann **„Beim nächsten Lauf alle vorhandenen Datei-Vorlagen
  ersetzen“** aktiviert werden. Die Option ist standardmäßig deaktiviert und
  erfordert eine Bestätigung, da auch eigene und geänderte Vorlagen unwiderruflich
  gelöscht werden. Die persönliche Building-Blocks-Sicherung wird beim
  erfolgreichen Zurücksetzen wiederhergestellt.

### Konfiguration

- Die Einstellungen sind nach Speicherort und Ablage, Windows-Oberfläche sowie
  Office und Vorlagen gruppiert. Eine Zusammenfassung zeigt die aktuelle Auswahl.
- Als Ziel dient ein Laufwerk oder der Windows-Ordner „Dokumente“; bei „Dokumente“
  ist die Laufwerksauswahl deaktiviert und OneDrive-Umleitungen werden berücksichtigt.
- Im erweiterten Modus stehen Wartungsoptionen und die Firmenmodus-Voreinstellung
  zur Verfügung. Diese aktiviert COM-Synchronisierung, Office-Preclose und Warm-up;
  die Einzeloptionen bleiben veränderbar.

### Building Blocks manuell bearbeiten

Über **Tools → Building Blocks manuell bearbeiten** kann die Building-Blocks-Datei
des aktuell angemeldeten Windows-Benutzers direkt in Word geöffnet werden.

- Standardpfad: `%APPDATA%\Microsoft\Document Building Blocks\<LCID>\16\Building Blocks.dotx`
- Vor dem Öffnen wird automatisch eine datierte Sicherung im Unterordner
  `_PC-Konfigurator-Backups` angelegt.
- Die manuelle Bearbeitung erfolgt anschließend vollständig in Word.
- Die Anwendung verändert den Inhalt bei diesem Vorgang nicht automatisch.

### Schriftart-Management

- Die auswählbaren Schriftfamilien sind in `src/font_options.py` festgelegt.
- Die mitgelieferten Schriften aus `data/Fonts` werden im Benutzerprofil installiert.
- Die gewählte Familie wird anschließend Templates und Office-Einstellungen zugeordnet
- Windows Font API und Benutzer-Registry werden genutzt

## Projektstruktur

```text
PC-Konfigurator-vX.Y.Z/
├── PC-Konfigurator.exe
├── README.md
├── BUILD-INFO.txt
├── docs/
│   ├── README.md
│   ├── DOKUMENTATION_ANWENDER.md
│   └── DOKUMENTATION_TECHNIK.md
├── data/
│   ├── Datei-Vorlagen/
│   │   └── Sonstiges/Standards/
│   │       ├── Normal.dotm
│   │       ├── Mappe.xltx
│   │       └── NormalEmail.dotm
│   └── Fonts/
│       ├── Aptos/
│       ├── Futura/
│       ├── Montserrat/
│       └── ...
└── logs/          # wird bei Bedarf erstellt
```

## Template-Verarbeitung im Detail

### SafeTemplateProcessor

- ZIP-basierte sichere Template-Bearbeitung
- Automatische Backup-Erstellung vor Modifikation
- XML-Namespace-bewusste Font-Einstellungen
- Integritätsprüfung mit Rollback bei Beschädigung
- Unterstützung für Word- und Excel-Templates

### Deployment-Ziele

- `Normal.dotm` → `%APPDATA%\Microsoft\Templates\`
- `Mappe.xltx` → `%APPDATA%\Microsoft\Excel\XLSTART\`
- `NormalEmail.dotm` → `%APPDATA%\Microsoft\Templates\`

## Installation und Verwendung

### Schnellstart

1. Keine Installation erforderlich.
2. Doppelklick auf `PC-Konfigurator.exe`.
3. Gewünschte Schriftfamilie auswählen.
4. Ziel und weitere Einstellungen wählen, die Zusammenfassung prüfen und über
   `Weiter` zur Ausführung wechseln.
5. `Vollständige Konfiguration starten` für die komplette Einrichtung wählen.
6. Status und Logs prüfen.

Vor dem Start der vollständigen Konfiguration müssen Microsoft Edge sowie
Microsoft Outlook, Excel und Word vollständig beendet werden. Der Konfigurator
fragt dies vor dem Lauf ausdrücklich ab.

### Entwicklung und Build-System

Hinweis zur Python-Umgebung (wichtig bei OneDrive/mehreren Rechnern):

- Virtuelle Umgebungen (`.venv`, `.venv-1` usw.) sind unter Windows nicht portabel und enthalten absolute Pfade.
- Deshalb niemals eine vorhandene venv zwischen Benutzerprofilen/Rechnern "mitnehmen".
- Stattdessen auf dem Zielrechner immer neu erzeugen (`.\setup.ps1`) und anschließend normal aktivieren.

```bash
# Python-Umgebung einrichten
.\setup.ps1

# Anwendung aus Source ausführen
python src/main.py

# Neues Build erstellen
.\build.ps1 -NoVersionBump
```

Der Build-Prozess ergänzt automatisch:

- Fonts
- Templates
- Dokumentation
- Hidden-Attribute für `logs`

## Technische Details

### Sicherheit und Template-Schutz

- ZIP-Integritätsprüfung vor Template-Bearbeitung
- Automatische Backup-Erstellung mit Rollback
- XML-sichere Modifikationen mit Namespace-Unterstützung
- Nur `HKEY_CURRENT_USER` wird geändert
- Vollständiges Logging aller Template- und Registry-Operationen

### Kompatibilität

- Windows 10 und Windows 11
- Office 2013, 2016, 2019, 2021 und Microsoft 365
- Outlook-E-Mail-Templates (`NormalEmail.dotm`)
- Funktioniert auch ohne Office-Installation für Windows-/Font-Teile

### Template-Verarbeitungszeiten

- `Normal.dotm`: Styles- und Theme-Anpassung
- `Mappe.xltx`: Font-Definitionen in `styles.xml`
- `NormalEmail.dotm`: Outlook-spezifische Formatierung
- Verarbeitungszeit typischerweise ca. 2 bis 5 Sekunden pro Template

## Changelog

Aktuelle Änderungen stehen auf der [Release-Seite](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/latest);
die folgenden Einträge sind historisch.

### v3.3.123 (11. Oktober 2026)

- Release- und Dokumentationsangaben auf den aktuellen Stand v3.3.123 gebracht.
- Keine Änderungen am Funktionsumfang gegenüber v3.3.99.
- [Release Notes](release/RELEASE_NOTES_v3.3.123.md) ·
  [GitHub-Release](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/tag/v3.3.123)

### v3.3.99 (29. September 2026)

- Der Desktop-Ordner des aktuellen Benutzers bleibt bei der Konfiguration im
  Explorer-Schnellzugriff angeheftet; Desktop-Umleitungen werden berücksichtigt.
- [Vollständige Release Notes](release/RELEASE_NOTES_v3.3.99.md) ·
  [GitHub-Release](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/tag/v3.3.99)

### v3.3.95 (22. September 2026)

- [Release Notes](release/RELEASE_NOTES_v3.3.95.md) ·
  [GitHub-Release](https://github.com/GoroTech-Tools/PC-Konfigurator/releases/tag/v3.3.95)

### v3.3.19 (20. Juni 2026)

Ältere Details: [Release Notes v3.3.19](release/_Archiv/RELEASE_NOTES_v3.3.19.md).

- **Explorer-Neustart robustifiziert:** Neustart wartet jetzt auf sichtbare Taskleiste (`Shell_TrayWnd`) statt nur auf einen laufenden `explorer.exe`-Prozess.
- **Shell-Recovery-Fallback ergänzt:** Bei verzögertem Shell-Rebind werden zusätzliche Recovery-Schritte ausgeführt (u. a. Re-Init von Shell-Komponenten und `userinit.exe`-Fallback).
- **Outlook-Template-Auflösung gehärtet:** Quellpfad für `NormalEmail.dotm` funktioniert jetzt auch in Direkt-/Script-Läufen ohne Bundle-Kontext.
- **Office-UI-Transparenz verbessert:** GUI zeigt konsistente Hinweise zu `Word/Outlook` und zur bekannten Einschränkung der modernen Outlook-Compose-Oberfläche.

### v3.3.9 (18. Juni 2026)

- **Bugfix `startmenu_guard.py`:** SyntaxError beim Modulimport behoben (GUID in
  f-String war nicht korrekt escaped → `invalid decimal literal`). Kontextmenü-
  klassisch/modern-Wechsel und Autostart-Hinterlegung sind jetzt funktionsfähig.
- **Bugfix `main.py`:** App-Start killt nicht mehr den Windows-Explorer. Der
  Startmenü-Guard schreibt den Modus beim Kaltstart still in die Registry
  (`auto_restart_explorer=False`); der Explorer wird nur noch bei manuellem
  Modus-Wechsel über die GUI neu gestartet.

### v3.3.8 (18. Juni 2026)

- Externer Startmenü-Autostart im Benutzerprofil hinterlegt:
  `%APPDATA%\PC-Konfigurator\startmenu-guard` + Eintrag im Startup-Ordner.
- Damit wird der gewählte Startmenü-Modus auch ohne manuellen App-Start
  bei jeder Windows-Anmeldung automatisch angewendet.

### v3.3.7 (17. Juni 2026)

- Startmenü-Guard erweitert: Modus ist nun in der GUI dauerhaft zwischen `🟦 Windows 11 (empfohlen)` und `🟧 Klassisch (Fallback)` umschaltbar.
- Start-Tab zeigt den aktiven Startmenü-Modus inklusive Live-Aktualisierung und Farbcodierung.
- Tab-Darstellung stabilisiert: problematische manuelle Tab-Skalierung entfernt (Hauptfenster + Registry-Detailfenster), Beschriftungen bleiben lesbar.
- Fensterhöhe dezent erhöht, damit Einstellungen im Bereich `Konfiguration` (u. a. Schriftgrößen) zuverlässig sichtbar sind.
- [Release Notes v3.3.7](release/_Archiv/RELEASE_NOTES_v3.3.7.md).

### v3.3.6 (08. Juni 2026)

- Office-Konfiguration robuster: Registry + COM-Synchronisierung für Word, Excel und Outlook.
- Word-Kompatibilitätskeys ergänzt (u. a. für buildabhängige UI-Zuordnungen).
- COM-Health vereinheitlicht in Log und Live-Status (`[COM-HEALTH] OK|DEGRADED`, Präfix `COM:`).
- Registry-Prüfung erweitert (Kontext mit User/SID/Elevation sowie Outlook-/Kompatibilitätskeys).

### v3.2.5 (28. April 2026)

- Registry-UX deutlich verbessert (übersichtlichere Darstellung, Erklärungen)
- Word-Startverhalten wiederhergestellt (Dokument beim Start nicht automatisch öffnen)
- `src/publish_release.ps1` für automatisiertes Release-Packaging hinzugefügt
- `SafeTemplateProcessor` erweitert
- `office_configurator.py` überarbeitet
- Build-Skript (`build.ps1`) verbessert

### v3.0.0 (26. April 2026)

- Dynamische Font-Familien-Auswahl aus dem Ordner `data/Fonts`
- Gewählte Font-Familie wird gezielt ins Benutzerprofil installiert
- Zuordnung der gewählten Familie zu Templates und Office-Konfiguration verbessert
- EXE- und Fenster-Icon korrigiert
- Release-ZIP enthält `_internal` und `logs` zuverlässig
- ZIP-Struktur vereinfacht
- Release-ZIP-Artefakte werden nicht mehr in Git versioniert

### v2.6.9 (26. April 2026)

- Build- und Packaging-Verbesserungen
- Portable Release mit Hidden-Verzeichnissen

### Frühere Versionen

- `v2.5.1`: Template-Revolution mit sicherer ZIP-Manipulation
- `v2.5.0`: Template-Fixes für `NormalEmail.dotm` und `Mappe.xltx`
- `v2.4.0`: große PowerShell-Implementierung

## Support

### Bei Problemen

1. Log-Dateien im Ordner `logs/` prüfen.
2. Windows-Ereignisanzeige kontrollieren.
3. Falls nötig als Administrator starten.

### Dokumentation

- `docs/README.md` – Dokumentations-Einstieg
- `docs/DOKUMENTATION_ANWENDER.md` – Detaillierte Benutzeranleitung
- `docs/DOKUMENTATION_TECHNIK.md` – Technische Dokumentation
- `docs/DOKUMENTATION_DIAGRAMME.md` – Mermaid-Quellen und SVG-Grafiken
- `src/` – Vollständiger Source-Code
- Inline-Kommentare in den Modulen

## Markdown-Regel (verbindlich)

Für Markdown-Dateien gelten im Repository verbindlich:

- **MD012**: Keine mehrfachen Leerzeilen hintereinander.
- **MD022**: Vor und nach Überschriften eine Leerzeile.
- **MD032**: Vor und nach Listen eine Leerzeile.

Die Regeln sind in `.markdownlint.json` hinterlegt und bilden die Standardroutine
für die Beseitigung von MD-Fehlern bei Doku-Änderungen.

Prüfroutinen:

- Manuell: `src/tools/lint-markdown.ps1`
- Automatisch im Build: `build.ps1` (abschaltbar mit `-SkipMarkdownLint`)
  - Stufe 1: Auto-Fix (`src/tools/lint-markdown.ps1 -Fix`)
  - Stufe 2: Verifikation ohne Fix (Gate-Lauf)

## Hilfs- und Prüfroutinen

Die unterstützenden Projektroutinen liegen unter `src/tools/`:

- `src/tools/lint-markdown.ps1` – führt Markdownlint für alle Markdown-Dateien im Repository aus.
- `src/tools/check-office-registry.ps1` – prüft zentrale Office-Registry-Sollwerte einschließlich offener Validierungspunkte.

### Markdown linten

```powershell
.\src\tools\lint-markdown.ps1
```

### Markdown linten und Auto-Fixes anwenden

```powershell
.\src\tools\lint-markdown.ps1 -Fix
```

### Office-Registry-Sollwerte prüfen

```powershell
.\src\tools\check-office-registry.ps1
```

### Office-Registry-Sollwerte als JSON ausgeben

```powershell
.\src\tools\check-office-registry.ps1 -AsJson
```

---

Python 3.13.15 | CustomTkinter 5.2.2 | PyInstaller 6.17.0
Für Bildungseinrichtungen und professionelle Anwender optimiert.
