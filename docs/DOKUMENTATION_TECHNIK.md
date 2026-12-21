# DOKUMENTATION_TECHNIK

Dokumentationsstand: 21.12.2026

Diese Fassung dokumentiert den aktuellen Quellstand, einschließlich
Startmenü-Guard, verzögerungsresistentem Explorer-Neustart,
Schnellzugriff-Anheftung, OneDrive-Retrys, Building-Blocks-Synchronisierung,
Datei-Vorlagen-Retentionslogik und erweiterten Office-/COM-Optionen.

## 1. Architekturüberblick

`PC-Konfigurator` besteht aus folgenden Schichten:

- **GUI/Orchestrierung** (`src/main.py`)
- **Office-/System-Konfiguration** (mehrere Module im `src/`-Verzeichnis)
- **Template-Schutz** (`SafeTemplateProcessor`, ZIP-Integritätsprüfung)
- **Build/Release-Automation** (`setup.ps1`, `build.ps1`, `src/publish_release.ps1`)

Ziel ist eine robuste, portable Auslieferung als Windows-EXE (`onefile`) inklusive
externer Assets aus `data/` (`data/Fonts`, `data/Datei-Vorlagen`) und Dokumentation.

```mermaid
flowchart LR
   A[GUI main.py] --> B[UI-Module src/ui]
   A --> C[Laufzeit-Module src/runtime]
   B --> D[Office und Registry-Konfiguration]
   C --> E[Asset-Bundle und Laufzeitpfade]
   D --> F[SafeTemplateProcessor]
   F --> G[Word Excel Outlook Templates]
```

_Mermaid-Quelle: `docs/diagramme/technik_systemuebersicht.mmd`_

## 2. Wichtige Projektstruktur

```text
PC-Konfigurator/
├── src/                       # Python-Anwendung + Module
├── data/
│   ├── Fonts/                 # Schriftarten (familienweise strukturiert)
│   └── Datei-Vorlagen/        # Office-Vorlagen und Arbeitsdateien
├── docs/                      # Projektdokumentation
├── build.ps1                  # Build-Orchestrierung + Versionierung
├── setup.ps1                  # venv-Setup + Dependencies
├── src/publish_release.ps1    # Veröffentlichung von ZIP-Artefakten
├── src/PC-Konfigurator.spec
├── README.md
└── src/BUILD-INFO.txt
```

## 3. Laufzeitfluss

1. Start der EXE/`src/main.py`
2. Navigation `Start` → **Weiter** → `Konfiguration` → **Weiter** → `Ausführung`
3. Auswahl von Schriftart, Optionen und Zielparametern
4. Konfigurationspipeline:
   - Datei-Vorlagen zurücksetzen (nur wenn zuvor bestätigt)
   - Datei-Vorlagen-Bibliothek synchronisieren und optional Ablagesystem bereitstellen
   - Registry-Anpassungen (HKCU)
   - Empfohlene Dateien/zuletzt verwendete Dateien/Sprunglisten deaktivieren
   - Explorer-Option „Immer Dateinamen und -inhalte suchen" aktivieren (`SearchFileNameAlways=1`)
   - Anwendungen im Startmenü standardmäßig als Liste darstellen
   - Office-Optimierungen
   - Edge- und Signatur-Backup wiederherstellen (falls aktiviert)
   - Template-Anpassungen über SafeTemplateProcessor
   - Font-Installation und Zuweisung
   - Edge-Profile und E-Mail-Signaturen sichern/aktualisieren (falls aktiviert)
   - Word-Einfügeoptionen per Registry und optional per COM synchronisieren
5. Ausführungsmodus:
   - `Einfach`: Vollständige Konfiguration
   - `Erweitert`: Vollständige Konfiguration oder Office-only
6. Logging und Ergebnisanzeige in der Oberfläche

Vor der Datei-Vorlagen-Synchronisation wird bei aktiviertem
`enable_office_preclose` ein Office-Preclose ausgeführt. Zusätzlich verhindert
`PCKonfiguratorGUI._execution_lock` parallele Konfigurationsläufe innerhalb
derselben Anwendung. Dadurch werden konkurrierende Zugriffe auf persönliche
Office-Dateien, insbesondere `Building Blocks.dotx`, vermieden.

### Building Blocks: benutzerbezogener manueller Editor

Die Word-Building-Blocks-Datei wird ausschließlich im Benutzerprofil gesucht:

`%APPDATA%\Microsoft\Document Building Blocks\<LCID>\<Office-Version>\Building Blocks.dotx`

Der Menüpunkt **Tools → Building Blocks manuell bearbeiten** ist unabhängig vom
Bedienmodus verfügbar. `run_manual_building_blocks_editor()` prüft zunächst die
Benutzerdatei, fragt die Aktion per Dialog ab, legt eine datierte Kopie unter
`_PC-Konfigurator-Backups` an und öffnet danach die Datei mit `os.startfile()`.
Es erfolgt dabei keine XML-Serialisierung und keine automatische inhaltliche
Änderung. Der vorhandene automatische Template-Flow bleibt davon getrennt:
`OfficeTemplateManager.update_building_blocks_template()` patcht eine vorhandene
Datei nur als optionalen Zusatzschritt bei der Office-Konfiguration.

Zusätzlich verwaltet `OfficeTemplateManager.sync_user_building_blocks_backup()`
die Sicherung unter
`Datei-Vorlagen\Sonstiges\Building Blocks\Building Blocks.dotx`. Die Routine
arbeitet nach dem „newest wins“-Prinzip: Eine neuere Benutzerdatei wird in die
Ablage kopiert; eine neuere Ablage-Datei wird vor dem manuellen Editor-Aufruf
ins persönliche `%APPDATA%`-Verzeichnis zurückgespielt. Fehlen beide Dateien,
wird einmalig die mitgelieferte Datei aus
`Sonstiges\Standards_BuildingBlocks\Building Blocks.dotx` ins Benutzerprofil
kopiert. Das persönliche Backup ist optional: Kann die
Datei wegen eines vorübergehenden Dateisystemfehlers nicht gelesen werden, wird
dies als Warnung protokolliert und die übrige Vorlagen-/Office-Konfiguration
läuft weiter.

### Aktueller Word-Standard

Die Word-Optionen „Jede Tabellenzeile mit einem Großbuchstaben beginnen" und
„Bilder einfügen" = „Mit Text in Zeile" sind inzwischen als Standardwerte in
der Office-Registry-Konfiguration des `PC-Konfigurator` hinterlegt.

Die Word-Schriftart- und Schriftgrößenanpassung ist auf die Absatzformatvorlagen
`Standard`/`Normal` und `Kein Leerraum`/`No Spacing` begrenzt. `docDefaults`,
Überschrift- und Titel-Formatvorlagen sowie die Word-Theme-Schrift werden nicht
global überschrieben.

### Outlook classic / Outlook 2024 LTSC

Outlook classic verwendet für die Nachrichten-Defaults mehrere Ebenen. Der
Konfigurator setzt deshalb für Office `16.0` (einschließlich Outlook 2024 LTSC)
und ältere unterstützte Office-Versionen:

- `HKCU\Software\Microsoft\Office\<Version>\Common\MailSettings`
   (`ComposeFontSimple`, `ReplyFontSimple`, `TextFontSimple` sowie die
   entsprechenden `*FontComplex`-Werte)
- `HKCU\Software\Microsoft\Office\<Version>\Outlook\Options` für
   `NewMailFont`, `NewMailFontSize`, `ReplyForwardFont`,
   `ReplyForwardFontSize` und den Legacy-Kompatibilitätswert
   `DefaultMailFont`
- die direkte Formatvorlage und die Theme-Schriften in `NormalEmail.dotm`

Die `FontSimple`-Werte enthalten die Office-kompatible Größenkodierung; die
`FontComplex`-Werte enthalten die HTML/CSS-Definitionen für Erstellen,
Antworten/Weiterleiten und Nur-Text. Beim XML-Patch werden neu benötigte
Word-Elemente backend-unabhängig korrekt angehängt und die ZIP-Datei vor dem
atomaren Austausch auf Integrität geprüft. Der Word-Standardpfad ändert die
Theme-Schrift weiterhin nicht global; nur die Outlook-Vorlage erhält diesen
zusätzlichen Patch, weil Outlook classic die Theme-Definition auswerten kann.

Der Registry-Prüfer `src/tools/check-office-registry.ps1` erwartet für den
aktuellen GUI-Standard Aptos mit 12 pt bei neuen Nachrichten und Antworten.

Die vier Word-Einfügewerte werden als DWORD gesetzt: `0` für ursprüngliche
Formatierung innerhalb desselben Dokuments, `1` für Formatierung zusammenführen
zwischen Dokumenten, `3` für Zielformatvorlagen bei Formatvorlagenkonflikten und
`2` für Nur-Text aus anderen Programmen. Die verwendeten Werte erscheinen im
Registry-Detailfenster.

```mermaid
flowchart TD
   A[Start-Tab] --> B[Weiter zu Konfiguration]
   B --> C[Parameter aus GUI]
   C --> D[Weiter zu Ausführung]
   D --> E{Bedienmodus}
   E -->|Einfach| F[Vollständige Konfiguration]
   E -->|Erweitert| G[Vollständige oder Office-only]
   F --> H[Registry und Office-Schritte]
   G --> H
   H --> I[Template-Backup]
   I --> J[Template-Anpassung]
   J --> K[Template-Deployment]
   K --> L[Statusausgabe und Logs]
```

_Mermaid-Quelle: `docs/diagramme/technik_datenfluss.mmd`_

## 4. Build-Pipeline (lokal)

### 4.1 Setup

`setup.ps1` erstellt/aktualisiert die virtuelle Umgebung (`.venv`) und installiert Abhängigkeiten.

### 4.2 Build (`build.ps1`)

- Versionsverwaltung über `src/build_info.py`
- Optionaler Versionssprung (`-NoVersionBump` deaktiviert ihn)
- PyInstaller-Build (bevorzugt via `.spec`)
- Post-Build über `src/post_build.py`
- Optionales ZIP-Release (`-SkipZip` überspringt)
- Release Notes mit Merkblatt-Link auf den jeweiligen Release-Tag

### 4.3 Post-Build (`src/post_build.py`)

Kopiert und validiert:

- `data/Fonts/`
- `data/Datei-Vorlagen/`
- `docs/`
- `README.md`
- `src/BUILD-INFO.txt`

`data/Aktualisierungen/` wird über die PyInstaller-Spezifikation in die EXE
und über `build.ps1` in den Release-Ordner aufgenommen.

Besonderheiten:

- fehlertolerantes Kopieren (OneDrive-Placeholder-resilient)
- Long-Path-Handling
- optionale Teilfreigabe bei Template-Lücken via `PCONFIG_ALLOW_PARTIAL_TEMPLATES=1`

Bei einem Release müssen lokal geänderte Dateien unter `data/Datei-Vorlagen/`
vor dem Commit geprüft und ausdrücklich mit veröffentlicht werden. Der
Release-Commit darf diese Vorlagen nicht stillschweigend auslassen; andere
unabhängige Arbeitsänderungen bleiben weiterhin ausgeschlossen.

### 4.4 Benutzerpfade und Edge-Backup

- `src/user_paths.py` liest `User Shell Folders\Personal` und berücksichtigt
   dadurch OneDrive-Umleitungen des Dokumente-Ordners.
- Ohne Umleitung wird `C:\Users\<Benutzer>\Dokumente` verwendet.
- `src/edge_profile_manager.py` verarbeitet Microsoft Edge unter
   `%LOCALAPPDATA%\Microsoft\Edge\User Data`.
- Outlook-Signaturen werden unter `%APPDATA%\Microsoft\Signatures` gelesen
   und separat in `Datei-Vorlagen\Sonstiges\E-Mail-Signaturen` abgelegt.
- Edge-/Signatur-Sicherung und -Wiederherstellung sind standardmäßig deaktiviert
   und können im erweiterten Modus aktiviert werden.
- Lokale Signaturen werden bei der Wiederherstellung nur ergänzt, wenn noch
   keine Signaturdateien vorhanden sind.
- Cache- und temporäre Edge-Daten werden nicht gesichert.

Bei einem Release müssen lokal geänderte Dateien unter `data/Datei-Vorlagen/`
vor dem Commit geprüft und ausdrücklich mit veröffentlicht werden. Der
Release-Commit darf diese Vorlagen nicht stillschweigend auslassen; andere
unabhängige Arbeitsänderungen bleiben weiterhin ausgeschlossen.

### 4.5 Datei-Vorlagen-Reset, -Synchronisation und Fehlerdiagnose

- `src/file_sync.py` (`FileSync`) stellt zwei Operationen bereit:
  - `sync_directories()` – Update-Modus (robocopy `/XO`/Python-Fallback).
    Der Anwendungslauf verwendet wegen der dateiweisen Rückfragen den
    Python-Modus: Fehlende Dateien werden kopiert und bei abweichenden Inhalten
    wird vor dem Überschreiben gefragt.
    Läuft bei **jedem** Lauf (`_sync_file_templates` in `main.py`), damit die
    mitgelieferte Vorlagenbibliothek im Ziel `Datei-Vorlagen` abgeglichen wird.
    `sync_directories()` prüft über `_is_robocopy_available()`, ob robocopy
    verfügbar ist, und delegiert dann an `_sync_with_robocopy()`; andernfalls
    verwendet es `_sync_with_python()`. `_sync_with_robocopy()` führt robocopy
    mit `/E` und `/XO` aus und schließt definierte temporäre bzw. Systemdateien
    und -ordner aus. Erfolgreiche Läufe werden geprüft und protokolliert;
    `_clean_old_robocopy_logs()` behält die neuesten drei Logs.
    Optional verarbeitet die Synchronisation nach erfolgreichem Kopieren die
    Löschvorgaben aus `data/Aktualisierungen`. Jede dort abgelegte Originaldatei
    bezeichnet direkt im Aktualisierungsordner alle gleichnamigen Dateien im
    Zielbaum `Datei-Vorlagen`, in Unterordnern nur den entsprechenden relativen
    Pfad. Dateinamen werden unabhängig von Groß-/Kleinschreibung verglichen;
    verknüpfte Zielverzeichnisse werden nicht durchsucht. Gleichzeitige globale
    und pfadbezogene Löschvorgaben für denselben Namen sind unzulässig.
    Gleiche Inhalte werden ohne Rückfrage gelöscht, bei
    Abweichungen wird die Löschung einzeln bestätigt. Ohne Bestätigung bleibt
    die Datei erhalten. Fehlende Dateien werden übersprungen; Verzeichnisse
    werden nicht gelöscht. Ein gleichzeitiges Vorkommen des Pfads in der
    Vorlagenquelle ist ein Fehler (bei globaler Löschvorgabe genügt derselbe
    Dateiname an beliebiger Stelle). Abgelehnte Löschungen werden beim nächsten
    Lauf erneut angeboten. Die Originaldateien müssen unverändert und dauerhaft
    in `Aktualisierungen` verbleiben; `.gitkeep` im Wurzelverzeichnis
    ist lediglich ein Platzhalter und keine Löschvorgabe. Löschfehler werden als
    Synchronisationsfehler gemeldet. Die Verzeichnisse werden direkt aus dem
    Projekt bzw. dem aktuellen EXE-Bundle gelesen, nicht aus einer eventuell
    veralteten Laufzeitkopie. Neue Löschvorgaben erfordern daher einen neuen
    Build; Änderungen nur am externen Release-Ordner aktualisieren die EXE nicht.
  - `reset_directory_from_source()` – löscht das Ziel vollständig (`shutil.rmtree`)
    und ersetzt es 1:1 durch die Quelle (`shutil.copytree`). Wird nur ausgeführt,
    wenn der Anwender die Option „Datei-Vorlagen zurücksetzen“ im Konfiguration-Tab
    zuvor per Dialog bestätigt hat (`_reset_file_templates` in `main.py`); die
    Option wird nach dem Lauf automatisch wieder deaktiviert. Eine vorhandene
    persönliche Building-Blocks-Sicherung wird vor dem Reset zwischengespeichert
    und nach erfolgreichem Ersetzen wiederhergestellt.
- `src/fs_retry.py` (`retry_on_oserror`) kapselt eine zentrale Retry-Logik für
  Dateisystem-Operationen: Bei `OSError` wird mit steigender Wartezeit (Start
  1,0 s, Faktor 1,3, Obergrenze 3,0 s, bis zu 12 Versuche → ca. 15–20 s Gesamt-
  wartezeit) wiederholt, bevor der Fehler weitergereicht wird. Grund: OneDrive
  kann während aktiver Synchronisierung neu angelegte Ordnerpfade kurzzeitig als
  nicht vorhanden melden (Platzhalter-/Reconciliation-Race). Verwendet von
  `edge_profile_manager.py` und `file_sync.py`.
- `sync_user_building_blocks_backup()` verwendet die Retry-Logik ebenfalls beim
   Kopieren der persönlichen `Building Blocks.dotx`. Nach ausgeschöpften
   Versuchen bleibt nur der optionale Backup-Teilschritt fehlgeschlagen; die
   eigentliche Datei-Vorlagen-Synchronisation wird nicht als Gesamtlauf markiert.
- `src/security_hints.py` (`describe_filesystem_error`) ergänzt `OSError`-Meldungen
  mit WinError 2/3/5 um einen Hinweis auf mögliche Blockaden durch den
  Kontrollierten Ordnerzugriff von Windows-Sicherheit oder andere Endpoint-/
  Antiviren-Richtlinien, ohne Sicherheitsmechanismen selbst zu umgehen.
- `src/edge_profile_manager.py` sichert Edge-Profile als ZIP-Archiv
  (`Sonstiges/Edge-Profile.zip`, `zipfile.ZIP_DEFLATED`) statt als unkomprimierten
  Ordner, da Profile durch IndexedDB/Extensions/Local Storage schnell mehrere
  hundert MB groß werden. `backup()` packt das Profil zunächst in ein temporäres
  Staging-Verzeichnis (`tempfile.mkdtemp`), zippt es atomar (`.pckconfig-tmp` +
  `os.replace`) und entfernt anschließend einen ggf. noch vorhandenen alten,
  unkomprimierten Backup-Ordner am selben Zielort. `restore()` entpackt das ZIP
  in ein temporäres Verzeichnis und kopiert von dort wie zuvor ins Live-Profil.
  E-Mail-Signaturen bleiben unkomprimiert (i. d. R. klein, unkritisch für den
  Speicherbedarf).

### 4.6 Schnellzugriff, Datenquellen und UI-Zustand

- `src/quick_access.py` ermittelt den Desktoppfad des aktuellen Benutzers über
  die Windows-Benutzereinstellungen und berücksichtigt OneDrive-Umleitungen.
  Der Desktop wird beim Anwenden der Windows-Einstellungen am Explorer-
  Schnellzugriff angeheftet. Weitere Verknüpfungen werden unter
  `Datei-Vorlagen\Sonstiges\Explorer-Schnellzugriff` verwaltet.
- `src/data_source_shortcut.py` legt bzw. aktualisiert im persönlichen
  Dokumente-Verzeichnis eine Verknüpfung zu
  `Datei-Vorlagen\Duisdorfer BüroKonzept KG\Datenquellen\Kontaktdaten DBK.xlsx`
  an. Ist `Meine Datenquellen` nicht vorhanden, wird gegebenenfalls der bestehende
  englische Ordner `My Data Sources` verwendet.
- `src/ui/state_store.py` speichert Benutzer- und Wartungsoptionen zwischen
  Starts. Die Zusammenfassung im Konfiguration-Tab wird aus denselben Variablen
  erzeugt und zeigt das effektive Ziel sowie die aktivierten Wartungsoptionen.
- Die Start- und Ausführungsansichten verwenden responsive Button-/Tab-
  Darstellungen. Die Ausführung kann eine parallele zweite Aktion durch eine
  Lauf-Sperre im Hauptfenster verhindern.

## 5. CI/CD und Releases

- Release-Artefakte werden lokal in `release/` erzeugt; ZIP-Dateien werden nicht
  in Git versioniert, sondern über das jeweilige GitHub-Release ausgeliefert.
- `.github/workflows/build-release.yml` baut Pull Requests, Pushes auf `main`
  und Versions-Tags (`vX.Y.Z`) sowie manuell gestartete Läufe. Der Publish-Job
  veröffentlicht nur bei `main` oder einem Versions-Tag.
- Der Workflow setzt den veröffentlichten Release standardmäßig mit
  `make_latest: true` als GitHub-„Latest“. Ein erfolgreicher Main-Lauf erzeugt
  den passenden Tag für die automatisch erhöhte Version; ein Tag-Lauf verwendet
  die Version des Tags.
- `src/publish_release.ps1` kopiert lokale ZIP-Dateien in ein Zielverzeichnis und
  veröffentlicht sie nicht selbst auf GitHub.

```mermaid
flowchart LR
   A[setup.ps1] --> B[build.ps1]
   B --> C[PyInstaller Onefile]
   C --> D[dist PC-Konfigurator-vX.Y.Z]
   D --> E[release ZIP + Release Notes]
   E --> F[Git Tag und GitHub Release]
```

_Mermaid-Quelle: `docs/diagramme/release_pipeline.mmd`_

## 6. Versionsmanagement

`src/build_info.py` enthält die Versionsvorgabe für lokale Builds. Bei einem
lokalen Versionssprung aktualisiert `build.ps1` auch `src/BUILD-INFO.txt`.
Die Dokumentation enthält keine fest eingetragene aktuelle Release-Version:
Der Link `releases/latest` verweist auf GitHubs zuletzt veröffentlichtes Release.
GitHub zeigt auf der Repository-Startseite `README.md` des Standard-Branches
`main`. Dokumentationsänderungen müssen deshalb nach Prüfung dorthin übernommen
werden; ein Build schreibt das README nicht automatisch zurück ins Repository.

Beim GitHub-Main-Branch-Build wird die Patch-Version gegenüber der höchsten
vorhandenen Versionsnummer in `src/build_info.py` oder einem `vX.Y.Z`-Git-Tag
erhöht. Der Workflow verwendet diese Version für den Build; daher kann die
Versionsnummer in `src/build_info.py` im Quellstand niedriger als die zuletzt
veröffentlichte Version sein. Der GitHub-Release-Tag lautet `vX.Y.Z`, der
Release-Name `PC-Konfigurator X.Y.Z`.

## 7. Risiken und Randbedingungen

- OneDrive-Placeholder können Asset-Kopiervorgänge beeinträchtigen
- Office/COM-Verfügbarkeit kann je Client variieren
- Große Asset-Bestände beeinflussen Build- und ZIP-Zeit

## 8. Testempfehlungen

### Smoke-Test

1. Build ausführen (`build.ps1 -NoVersionBump`)
2. EXE starten
3. Konfiguration mit Standardwerten durchführen
4. Logausgabe auf Fehler/Warnungen prüfen
5. Prüfen, dass die Edge-/Signatur-Schritte im Laufstatus erscheinen
6. Bestätigungsdialog beim vollständigen Lauf mit „Nein“ und anschließend mit
   „Ja“ prüfen

### Behobene Fehler (v3.3.9)

**1. `startmenu_guard.py` – SyntaxError beim Modulimport (f-String GUID)**

Die GUID `{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}` war in `_build_guard_ps1()`
direkt als Literal in einem f-String gesetzt. Python interpretierte `{86...}` als
Formatierungsausdruck und warf `SyntaxError: invalid decimal literal` bereits beim
Import, wodurch das gesamte Modul nicht geladen werden konnte. Kontextmenü-Klassik/
Modern-Wechsel und Autostart-Hinterlegung waren damit funktionslos.

**Fix:** Die Konstante `WIN11_CLASSIC_CONTEXTMENU_CLSID` wird jetzt per
`{WIN11_CLASSIC_CONTEXTMENU_CLSID}` in den f-String interpoliert.

**2. `main.py` – Explorer-Kill beim App-Start**

`_run_startmenu_guard()` wurde beim Kaltstart der App immer mit
`auto_restart_explorer=True` aufgerufen. Sobald der gespeicherte Modus nicht mit
dem aktuellen Registry-Stand übereinstimmte (z. B. frische ZIP-Installation ohne
vorhandene `gui_state.json`), wurde `taskkill /F /IM explorer.exe` ausgeführt. Das
destabilisierte die Shell und verhinderte einen sofortigen zweiten EXE-Start
(`Failed to load Python DLL`-Fehler aus `%TEMP%\_MEI...`).

**Fix:** `_run_startmenu_guard()` erhält einen Parameter `auto_restart_explorer`.
Beim Kaltstart wird `False` übergeben — der Autostart-Guard (Startup-Ordner) sorgt
beim nächsten Login für die Wirkung. Nur bei manueller GUI-Modus-Änderung wird
weiterhin `True` übergeben (sofortige sichtbare Wirkung gewünscht).

### Behobene Fehler (v3.3.19)

#### 1) Explorer-Neustart: Explorer-Prozess lief, Taskleiste blieb unsichtbar

In einzelnen Umgebungen war `explorer.exe` bereits wieder gestartet, die Shell war
jedoch noch nicht vollständig reinitialisiert (Taskleiste fehlte weiterhin).

**Fix:** Neustartlogik wurde auf Sichtbarkeitsprüfung der Taskleiste (`Shell_TrayWnd`)
umgestellt und um Recovery-Fallbacks erweitert (zusätzlicher Explorer-Start,
Shell-Komponenten-Reinit, `userinit.exe`-Fallback).

#### 2) Direktlauf-Warnung „Outlook-Vorlage nicht gefunden"

Bei Script-/Direktläufen konnte die Quellvorlage `NormalEmail.dotm` je nach
Runtime-Kontext fälschlich als fehlend gemeldet werden.

**Fix:** Robuste Kandidatenauflösung mit mehreren Basispfaden (Runtime-Root,
Projektwurzel, `cwd`) implementiert; Warnung tritt im validierten Direktlauf
nicht mehr auf.

### Sonder-Smoke-Check (31.05.2026): Explorer-/Startmenü-Registry

Durchgeführter Verifikationstest der neu ergänzten Windows-Registry-Werte
(`Hidden`, `Start_Layout`, `Start_TrackProgs`, `Start_TrackDocs`,
`Start_Show*`) auf dem Zielsystem:

- Systemstand: `Windows 11 Pro`, Build `26100.8524`
- Ergebnis Konfigurationslauf: `success = true`
- Vorher/Nachher-Vergleich der relevanten Explorer-Keys: stabil auf Zielwerten (`1`)
- Start-Zweig erkannt: `VisiblePlaces` ist vorhanden (build-spezifische Start-Ordnermatrix)
- Hinweis: `TaskbarDa` meldete lokal Zugriff verweigert, ist jedoch als optionaler Wert
   klassifiziert und blockiert den Lauf nicht

Damit ist die neue Registry-Logik für „Ausgeblendete Elemente anzeigen“ sowie die
Startmenü-Fallback-Werte technisch verifiziert.

### Behobene Fehler (v3.3.79–v3.3.84)

#### 1) Edge-/Signatur-Backup schlug unter OneDrive fehl (`WinError 2/3`)

Beim Anlegen von `Datei-Vorlagen\Sonstiges\Edge-Profile` bzw.
`...\E-Mail-Signaturen` trat sporadisch `FileNotFoundError` auf, wenn OneDrive
gerade aktiv synchronisierte (Platzhalter-/Reconciliation-Race). Ursprünglich
zu kurze Retry-Versuche (~1,2 s) reichten nicht aus.

**Fix:** Zentrales Retry-Modul `src/fs_retry.py` (`retry_on_oserror`) mit
steigender Wartezeit (bis ca. 15–20 s Gesamtwartezeit) in
`edge_profile_manager.py` und `file_sync.py` verwendet.

#### 2) Datei-Vorlagen-Zielordner blieb (fast) leer

Die mitgelieferte Vorlagenbibliothek (`data/Datei-Vorlagen`) wurde nie ins
Zielverzeichnis kopiert — nur die Registry (`PersonalTemplates`) zeigte
dorthin. Die dafür vorgesehene `FileSync`-Klasse war im Code vorhanden, aber
nicht in den Ablauf eingebunden.

**Fix:** Neuer Schritt „Datei-Vorlagen-Bibliothek synchronisieren“
(`_sync_file_templates` in `main.py`) läuft bei jedem Lauf im Update-Modus
(robocopy `/XO`, keine Löschung, keine Überschreibung neuerer Zieldateien).

#### 3) Fehlermeldungen ohne Diagnosehinweis

Fehler wie `WinError 2/3/5` beim Schreiben in geschützte Ordner (z. B. durch
den Kontrollierten Ordnerzugriff von Windows-Sicherheit) waren für Anwender
schwer einzuordnen.

**Fix:** Neues Modul `src/security_hints.py` (`describe_filesystem_error`)
ergänzt betroffene Fehlermeldungen um einen konkreten Hinweis, ohne
Sicherheitsmechanismen zu umgehen.

#### 4) Neue Option „Datei-Vorlagen zurücksetzen“

Ergänzt im Konfiguration-Tab, standardmäßig deaktiviert, mit
Bestätigungsdialog (Datenverlust-Hinweis) und automatischer Rücksetzung nach
dem Lauf. Nutzt `FileSync.reset_directory_from_source()`.

### Regression

- je eine Ausführung pro wichtiger Font-Familie
- Office-only und vollständige Konfiguration testen
- Template-Backup/Restore gezielt validieren
- OneDrive-Szenario mit teilweise offline Dateien prüfen
