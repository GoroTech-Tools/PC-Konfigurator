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

## Dokumentationsstand 21.12.2026

Die Dokumentation berücksichtigt den aktuellen Quellstand einschließlich:

- persistenter Auswahl von Windows- und Office-Einstellungen inklusive
  Zusammenfassung vor dem Lauf;
- Startmenü-/Kontextmenü-Modus, dauerhafte Benutzer-Autostart-Hinterlegung und
  verzögerungsresistenten Explorer-Neustart;
- Desktop-Anheftung im Explorer-Schnellzugriff und Sicherung weiterer
  Schnellzugriff-Verknüpfungen;
- Edge-/Signatur-Synchronisierung, OneDrive-Retry-Logik und diagnostische
  Windows-Sicherheits-Hinweise;
- Datei-Vorlagen-Synchronisierung, Löschvorgaben, einmaligen Reset und
  berücksichtigten Datenquellen-Verknüpfung;
- Building-Blocks-Sicherung, manuellen Word-Editor und optionalen
  Office-Preclose;
- Firmenmodus-Voreinstellung, COM-Synchronisierung, Office-Warm-up und
  Outlook-Standardfonts einschließlich Office 2024 LTSC.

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
  automatisch mit dem Zielordner abgeglichen. Fehlende Dateien werden kopiert;
  vor dem Überschreiben abweichender Dateien wird nachgefragt.
  Vorübergehende Dateisystemfehler werden erneut versucht; bei bestimmten
  Windows-Dateifehlern kommt Robocopy als Ausweichlösung zum Einsatz.
  Bleibt ein Kopierfehler bestehen, wird der Abgleich als fehlgeschlagen gemeldet.
- Veraltete Vorlagen können aus dem Ziel entfernt werden: Dazu wird die
  ursprüngliche Datei mit unverändertem Inhalt nach `data/Aktualisierungen`
  verschoben und mit einem neuen Build veröffentlicht. Liegt sie direkt im
  Aktualisierungsordner, werden **alle** gleichnamigen Dateien im Zielbaum
  berücksichtigt. In einem Unterordner gilt dagegen nur der entsprechende
  relative Pfad unter `Datei-Vorlagen`. Die Vorlage darf nicht zugleich in der
  aktiven Vorlagenbibliothek vorhanden sein. Beim nächsten Abgleich werden
  identische Zieldateien gelöscht. Bei Abweichungen entscheidet der Anwender
  für jede Datei einzeln; die Löschung ist unwiderruflich.
  Andere Dateien und Ordner bleiben erhalten. Die Löschvorgabe muss für spätere
  Aktualisierungen erhalten bleiben, damit auch länger nicht aktualisierte
  Installationen berücksichtigt werden. Abgelehnte Löschungen werden beim
  nächsten Abgleich erneut angeboten.
- Nach erfolgreichem Abgleich wird im persönlichen Dokumente-Ordner unter
  `Meine Datenquellen` eine Windows-Verknüpfung zu
  `Datei-Vorlagen\Duisdorfer BüroKonzept KG\Datenquellen\Kontaktdaten DBK.xlsx`
  angelegt bzw. aktualisiert. Ein vorhandener Ordner `My Data Sources` wird
  verwendet, wenn `Meine Datenquellen` nicht existiert.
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

#### Linux-Entwicklungsumgebung

Für Tests und Markdown-Prüfungen werden Python mit `venv`, `pip` und Tkinter, Node.js
mit npm, Git, curl, tar und sha256sum benötigt. Das Setup installiert
PowerShell bei Bedarf projektlokal sowie die Python- und Markdown-Abhängigkeiten:

```bash
bash src/tools/setup-linux.sh
source src/tools/activate-linux.sh
```

In jeder neuen Shell muss die Aktivierung erneut ausgeführt werden. Der
Copilot-Cloud-Agent führt das Setup beim Start automatisch aus. Die Erstellung
der Windows-EXE benötigt weiterhin eine Windows-Umgebung.

## Technische Details

### Sicherheit und Template-Schutz

- GitHub Actions prüft Python-Code mit CodeQL und die abrufbare Git-Historie mit
  Gitleaks bei Pushes auf `main`, Pull Requests und wöchentlich. CodeQL-Ergebnisse
  erscheinen unter GitHub Code Scanning; Gitleaks-Funde stehen maskiert im
  Workflow-Protokoll. Dies ersetzt keinen GitHub Push-Schutz.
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

## Support

### Bei Problemen

1. Log-Dateien im Ordner `logs/` prüfen.
2. Windows-Ereignisanzeige kontrollieren.
3. Falls nötig als Administrator starten.

### Dokumentation

- `docs/README.md` – Dokumentations-Einstieg
- `docs/DOKUMENTATION_ANWENDER.md` – Detaillierte Benutzeranleitung
- `docs/DOKUMENTATION_TECHNIK.md` – Technische Dokumentation
- `docs/diagramme/DOKUMENTATION_DIAGRAMME.md` – Übersicht der Mermaid-Quellen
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
