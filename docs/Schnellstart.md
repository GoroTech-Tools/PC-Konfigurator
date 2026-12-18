# Schnellstart

## Herunterladen und vorbereiten

1. Öffne [GitHub Releases](https://github.com/GoroTech-Tools/PC-Konfigurator/releases) und lade das ZIP-Archiv des gewünschten Releases herunter.
2. Öffne den Download-Ordner im Explorer. Klicke mit der rechten Maustaste auf die ZIP-Datei und wähle **Alle extrahieren…**. Bestätige den Zielordner mit **Extrahieren**.
3. Öffne den entpackten Ordner und verschiebe den darin enthaltenen PC-Konfigurator-Ordner auf dein privates Laufwerk, zum Beispiel in einen eigenen Ordner auf `P:`. Warte, bis der Kopiervorgang abgeschlossen ist.
4. Prüfe, dass sich im verschobenen Ordner die Datei `PC-Konfigurator.exe` befindet. Lösche anschließend das heruntergeladene ZIP-Archiv, wenn du es nicht mehr benötigst.

## Windows Defender SmartScreen

Beim ersten Start kann Windows Defender SmartScreen melden, dass der Computer geschützt wurde und der Start einer unbekannten App verhindert wird. Das kann bei einer App mit unbekanntem Herausgeber erscheinen und bedeutet nicht automatisch, dass die Datei schädlich ist. Es ist aber auch keine Sicherheitsfreigabe.

Fahre nur fort, wenn du den PC-Konfigurator direkt aus dem oben verlinkten offiziellen GitHub-Release heruntergeladen hast und der App-Name `PC-Konfigurator.exe` lautet. Bei einer verwalteten Firmenumgebung oder wenn du Herkunft bzw. Datei nicht sicher bestätigen kannst, wähle **Nicht ausführen** und frage die IT.

1. Klicke in der ersten Meldung auf **Weitere Informationen**.

   ![SmartScreen-Meldung mit „Weitere Informationen“](abbildungen/Defender_SmartScreen_1.png)

2. Prüfe, dass als App `PC-Konfigurator.exe` angezeigt wird. Wenn du der Herkunft vertraust, klicke auf **Trotzdem ausführen**. Andernfalls wähle **Nicht ausführen**. SmartScreen oder andere Windows-Sicherheitseinstellungen müssen dafür nicht deaktiviert werden.

   ![SmartScreen-Meldung mit App-Name und Auswahl „Trotzdem ausführen“](abbildungen/Defender_SmartScreen_2.png)

## App starten und im einfachen Modus verwenden

1. Öffne den PC-Konfigurator-Ordner auf deinem privaten Laufwerk und doppelklicke auf `PC-Konfigurator.exe`. Eine klassische Installation ist nicht erforderlich.
2. Wähle im Start-Tab den Bedienmodus **Einfach** und klicke auf **Weiter**.
3. Prüfe im Tab **Konfiguration** die vorausgewählten Optionen und passe sie bei Bedarf an. Klicke anschließend auf **Weiter**.
4. Schließe Microsoft Word und Excel und starte im Tab **Ausführung** mit **Vollständige Konfiguration starten**. Bestätige die angezeigte Abfrage, damit der Lauf beginnt.
5. Warte, bis die Ausführung abgeschlossen ist, und prüfe die angezeigte Statusmeldung.

## Word-Bausteine mit Building Blocks.dotx

Über **Tools → Building Blocks manuell bearbeiten** kannst du die Word-Bausteine deines Windows-Benutzerkontos in Word bearbeiten. Dazu gehören wiederverwendbare Inhalte wie Textbausteine und andere Building Blocks. Schließe Office-Programme möglichst vorher und bestätige die Sicherheitsabfrage. Vor dem Öffnen wird automatisch eine datierte Sicherung angelegt.

Der PC-Konfigurator sichert die persönliche `Building Blocks.dotx` zusätzlich in der Datei-Vorlagen-Ablage. So kann die Datei beim späteren Bearbeiten wiederhergestellt werden; wenn dort eine neuere Sicherung liegt, wird diese verwendet. Der Menüpunkt ist unabhängig vom einfachen oder erweiterten Bedienmodus verfügbar.
