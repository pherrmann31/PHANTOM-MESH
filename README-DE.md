# PHANTOM MESH 3.0.9 – Philipp Herrmann

Eigene, nicht offizielle Meshtastic-Firmware für **LILYGO T-Deck / T-Deck Plus mit LCD (ESP32-S3, 16 MB Flash)**.
Das Mesh-Protokoll basiert unverändert auf Meshtastic 2.8.4 / Firmware-Commit 518d1da; deshalb kann in der Meshtastic-App oder in Image-Metadaten weiterhin 2.8.4 erscheinen. PHANTOM-Firmware-Version: 3.0.7.

## Neu in 3.0.9 – Status und Chatfarben
- 20 integrierte Signale, 10 eigene SD-WAV-Plätze (auch Sprachansagen), individuelle Tonzuordnung und Lautstärke.
- Hörprobe, dauerhafte Speicherung, Migration, Standardton-Fallback und Notfallpriorität.
- Siehe `SOUND-3.0.8.md` und `START-HIER-3.0.9.txt`. Keine Sprachnachrichten.

## Übernommen aus 3.0.7
**Quellcode-Releasekandidat.** Die neue Firmware wird erst mit dem erfolgreichen GitHub-Actions-Lauf gebaut und als Latest veröffentlicht. Keine BIN/PMU der 3.0.7 enthalten; keine alten Firmwaredateien verwenden. Vorhandene 3.0.6-Nachweise sind unter `history/3.0.6` archiviert.

- SETUP: Modus, Anzeige, Töne, Firmware-Update, Geräteinfo; Neustart/Ausschalten ausschließlich Admin.
- Admin: thematisch sortierte Rubriken und klare Zuständigkeit (Familienkanal nur in Funk & Kanäle bearbeiten, SD neu einlesen nur in System & SD, WLAN-Unterseite, Nachrichten-Banner in Nachrichten).
- Direkte Tonsteuerung; einheitliche Beschriftung, oben verankertes Zurück in den eigenen Einstellungsseiten, Ton-/Update-Dialogen. Native Upstream-Unterdialoge bleiben erhalten und müssen am Gerät geprüft werden.
- CI prüft die tatsächliche Menüzuordnung, echte Host-LVGL-Menüregression sowie Ton-/Update-Dialoge vor Veröffentlichung. Details in `MENUE-3.0.7.md`, `PRUEFSTATUS.txt`, `TESTS-3.0.7.txt`.
- Zum Einspielen ins bestehende GitHub-Desktop-Repository die Anleitung `START-HIER-3.0.9.txt` befolgen.

## Neu in 3.0.6 (historisch)
- Fehler behoben: Der alte Meshtastic-Klingelton-Menüpunkt wird auf LCD-T-Deck nicht mehr durch die Initialisierung sichtbar. Jede Unterseite zeigt ausschließlich ihre zugeordneten, verfügbaren Elemente.
- Benutzer: Anzeige/Sprache, Töne/Benachrichtigungen, Firmware-Update, Moduswechsel, Geräteinformationen, Neustart.
- Admin: Moduswechsel, Funk/Kanäle, Netzwerk, GPS/Karte, Familie/SOS, Nachrichten, Knoten/Favoriten, Gerät/Anzeige, Töne/Meldungen, Sicherheit, System/SD, Diagnose. Nachrichten/Chat und technische Diagnose getrennt; Töne nur in der eigenen Rubrik. Home-Glocke (falls sichtbar) öffnet dieselbe Rubrik.
- LovyanGFX 1.2.35 per gepinntem Upstream-Archiv für GitHub Actions statt fehlgeschlagenem Registry-Lookup.
- Direktupdate von 3.0.4 oder 3.0.5 über PMU2; kein neuer Schlüssel, keine Änderung der Partitionen.

## Neu in 3.0.5 (weiterhin enthalten)
- Sieben eigene, unterscheidbare Signaltöne: Nachricht, Alles OK, Hilfe, SOS/Notfall, Familienalarm, Testalarm und Software-Update.
- Einstellungen → Benachrichtigungen → Töne & Alarme: Lautstärke 20–100 % (relativ zur sicheren Hardwareverstärkung), normale Töne stumm, aktiven Alarm lokal stoppen. Admin → Töne/Meldungen → Töne & Alarme: pro Ereignis Standard, Alternative oder Aus; lokale Hörprobe ohne Funknachricht; Notfall/Familienalarm trotz Stummmodus wählbar.
- Die neue Tonsteuerung nutzt den bestehenden I2S-Lautsprecher. Der Standard ist 80 %, normale Töne an, Notfall trotz Stumm an. Die Einstellungen werden im NVS gespeichert. Notfall/Familienalarm wiederholen für ca. 12 Sekunden, niedrigere Prioritäten unterbrechen den Alarm nicht. Kanal 2 wird über den Platz, nicht den Namen erkannt; andere Kanäle bleiben normale Nachrichten. Testalarme sind keine Notfälle. Ton und Zustellbestätigung sind voneinander unabhängig.
- OTA-Update 3.0.4 → 3.0.5 über das normale öffentliche GitHub-Release (PMU2). Automatische Prüfung beim Start nach WLAN; beim verfügbaren Update Hinweis auf Home und optionaler Ton. Keine automatische Installation ohne Zustimmung.
- Vor Nutzung als Notfalllösung: zwei Geräte vor Ort testen; kein Ersatz für amtliche Warnsysteme oder Notruf.

## Neu in 3.0.4
- Behebt ESP_ERR_HTTP_INVALID_TRANSPORT: Der T-Deck SDK-Build hatte den HTTPS-Transport deaktiviert. Aktiviert HTTPS und die vollständige ESP-IDF CA-Bundle mit Kapazität 200.
- Neue Compiler- und CI-Prüfung verhindert einen Release mit deaktiviertem HTTPS oder unzureichendem Zertifikatsbundle.
- PMU2 bleibt kompatibel mit 3.0.3: einmalig per SD auf 3.0.4 aktualisieren, kein USB und kein Schlüssel erforderlich. HTTPS-Zertifikatsprüfung bleibt aktiv.
- Bisherige Funktionen, Update-UI und OTA-Partitionen bleiben unverändert. Ohne digitale Firmware-Signatur (ausdrücklicher Nutzerwunsch); SHA-256 ersetzt keinen Herkunftsschutz.

## Aus 2.9.4 übernommen
- Chat: Uhr (wartet), Häkchen (im Mesh gehört), zwei Häkchen (Direkt-ACK bzw. Lesebestätigung), Warnsymbol (Fehler); grüner Rahmen bei expliziter Lesebestätigung, roter bei Fehler, weißer Rahmen bei Funk-ACK. Text wird unverändert angezeigt, auch # und Umlaute. Admin sieht Zeit, bekannte Hops, Signalwerte und ID, Benutzer keine technischen Details. Nur PHANTOM-Geräte mit der Lesefunktion können gelesen explizit bestätigen; Funk-ACK ist keine Lesebestätigung. Ein Kanal-ACK belegt nicht die Zustellung an alle Mitglieder.
- Dialoge: zentrierte, scrollbare Fenster; Neustart/Abbrechen getrennt, längere Meldungen umbrochen.
- Karte: Raster-PMTiles-Header prüfen; im Offline-Modus Archiv-Zoomgrenzen übernehmen und bei Auswahl/Start auf aktuelles GPS im Archiv oder Archiv-Zentrum springen. Die Archivmitte ist **kein** GPS-Fix. Admin-Diagnose zeigt SD, Stile und erkannte Rasterarchive. XYZ-PNG bleibt möglich, dort den Ausschnitt manuell wählen. Online-URL-Einstellungen bleiben.
- Admin → System → Firmware-Update: manuelle Prüfung, SD; Versions-/Ziel-/Kanal-/Längenprüfung, HTTPS-Zertifikatprüfung, SHA-256, inaktiver OTA-Slot, abschließende ESP-Imageprüfung und Teststart. Der zuletzt verwendete Benutzer-/Adminmodus und bisherige Funktionen bleiben.
- Kein automatischer Firmware-Download und keine automatische Installation am Gerät; kein eigener Update-Schlüssel im Quellcode.

## 1. USB-Alternative (nur bei passender App0-Installation)
Sichert Konfiguration, Kanäle und SD-Daten. Gerät laden. Nur LCD-Modelle mit 16 MB. Für Geräte mit einer unveränderten App0-Belegung (nach einem OTA-Slotwechsel NICHT voraussetzen!): im [Meshtastic Web Flasher](https://flasher.meshtastic.org/) T-Deck (Touch/LCD) wählen, lokale USB-update.bin laden, kein Full Erase. Falls der Flasher keine eigene Datei anbietet, nicht versehentlich die Standardfirmware flashen; alternative USB-Wiederherstellung nur mit passender Slot-/Bootloaderprüfung.
Die USB-factory.bin enthält Bootloader @0x0, Partitionen @0x8000, App @0x10000, und aufgefüllte Zwischenbereiche. Nur für Wiederherstellung/Erstinstallation; **kann Einstellungen löschen**. Nie als OTA-Datei verwenden.
Vor Einsatz als Familien-Notfallkommunikation: ein Testgerät vollständig prüfen; ein zweites Gerät und eine funktionierende Alternative bereithalten. Nicht allein auf dieses Projekt verlassen. Keine Hardwareprüfung in dieser Build-Umgebung.

## 2. Offlinekarte Fluorn-Winzeln
SD-ZIP-Struktur aus SD-Karte ergänzen, nicht über vorhandene Nutzerdaten schreiben. Echte Kartendaten sind nicht enthalten.
Downloadanbieter: https://download.tiles.coalition.space/ (Berechtigungen des Anbieters beachten.)
Fluorn-Winzeln + 30 km, Raster-PNG PMTiles v3, Zoom 8–15 empfohlen (nicht pauschal 0–18). Speichern als
```
/maps/Fluorn-Winzeln/Fluorn-Winzeln.pmtiles
```
Alternativ XYZ: /maps/Fluorn-Winzeln/13/4289/2830.png (nur Pfadbeispiel).
Admin → System & SD → SD-Karte neu einlesen; dann Admin → GPS & Karte → Kartenstil wählen → NUR OFFLINE einschalten; Karte öffnen. Falls kein Bild: Datei/Ordnername, gültiges Rasterarchiv, SD (FAT32 oder unterstütztes exFAT), Zoom und Ausschnitt kontrollieren. Vektor-PMTiles und GeoJSON sind keine Rasterkarten. Genauere SD-Anleitung im Ordner SD-Karte.

## 3. GitHub Desktop / vollständiges reproduzierbares Projekt
1. ZIP entpacken; der Ordner mit README-DE.md, setup.py, patches/, VERSION und .github/ ist das Projekt. Git und Python 3.12 installieren.
2. Bei vorhandenem Repository dessen aktuellen Stand prüfen und den Inhalt des entpackten Projektordners (inklusive versteckter Dateien) hineinkopieren; .git erhalten. Nicht die ZIP selbst oder eine zusätzliche Ordnerebene hochladen.
3. Für neue Einrichtung: GitHub Desktop → Add local repository / Publish repository `pherrmann31/PHANTOM-MESH`. Für den Geräte-Download muss das Release-Repository öffentlich erreichbar sein. Keine private Konfiguration, privaten Karten oder Schlüssel hochladen.
4. Commit/Push. Actions → PHANTOM MESH - LCD build → Run workflow (oder Push auf main). Es werden die exakt festgelegten öffentlichen Upstream-Commits geladen, Patches angewendet, kompiliert und Images geprüft. Nur der main-Releasejob veröffentlicht nach erfolgreichem Build; PR-Builds können nicht veröffentlichen.
5. Lokal alternativ:
```sh
python -m pip install platformio==6.2.0 cryptography
python setup.py --build
python tools/release.py collect --build checkout/firmware/.pio/build/t-deck-tft --out dist --version 3.0.9
python tests/test_release.py dist/PHANTOM-MESH-TDeck-OTA.bin checkout/firmware/.pio/build/t-deck-tft/partitions.bin 3.0.9
```
Die Quellen sind als kumulative Git-Patches mit gepinnten Upstream-Commits enthalten; es handelt sich nicht um ein bereits ausgechecktes vollständiges SDK. setup.py lädt die Originalquellen, Submodule und den Toolchain-Abhängigkeiten. Lizenztexte und Autorenhinweise bleiben erhalten. HISTORIE-2.9.3.md enthält ältere Details, nicht den aktuellen Prüfstatus. Actions wurden vorbereitet, nicht auf GitHub ausgeführt. Den grünen Build- UND Release-Job abwarten. Die USB-BINs stehen erst nach einem erfolgreichen Build im CI-Artefakt zur Verfügung.

## 4. GitHub
Keine Schlüsselerstellung oder Signatur. Nach Übernahme ins bestehende Repository: Commit und Push. GitHub Actions nutzt den automatisch bereitgestellten GITHUB_TOKEN mit Contents write nur im Releasejob.
## 5. Updates
START-HIER-3.0.9.txt erklärt Veröffentlichung und OTA-Test. 3.0.6 soll nach erfolgreichem CI-Lauf direkt per PMU2 auf 3.0.9 aktualisieren; 3.0.4/3.0.5 sind ebenfalls PMU2-kompatibel, 3.0.3 nur zuverlässig per SD. Reale Geräteinstallation noch nicht bestätigt. Ein signaturpflichtiges Altgerät akzeptiert PMU2 nicht. Nach Wechsel genügt VERSION erhöhen und Push. SD: nur PHANTOM-MESH-UPDATE.pmu aus dem vertrauenswürdigen Release nach /phantom-ota/. Keine separate Authentisierung der Firmware – kompromittierte GitHub-Releases oder manipulierte SD-Pakete können neue Prüfsummen enthalten.

## 6. Rollback und Abnahme
App0: 0x10000–0x64ffff; App1: 0x650000–0xc8ffff. Beide 0x640000 = 6.553.600 Byte. OTADATA 0xe000 (8 KiB), NVS 0x9000. Update schreibt ausschließlich in den anderen App-Slot, erst bei gültigem Image und SHA-256 wechselt die Bootpartition.
Der ESP-IDF/Arduino-SDK-Build hat CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE aktiviert. PHANTOM verschiebt Arduino-Autoakzeptanz durch verifyRollbackLater() bis zur manuellen Bestätigung. Nach dem Update Teststart: Funk und Bedienung prüfen, dann „JA, ALLES OK“ einmal drücken. Bei Fehler „PROBLEM: ZURÜCK (LANG)“ lange drücken bzw. vor Bestätigung erneut starten, sofern der installierte Bootloader das Rollback unterstützt. Ein Stromverlust während des Downloads lässt den bisherigen Bootslot aktiv. Ein Reset im unbestätigten Teststart kann zum vorigen Slot zurückführen. Rollback ersetzt keine Datensicherung (NVS/SD werden dadurch nicht zurückgesetzt).
WICHTIG: App-USB-Update aktualisiert den Bootloader nicht. Auf einem Gerät mit unbekanntem Bootloader ist Rollback nicht garantiert. Vor Freigabe mit einem Testgerät und einer bekannten, passenden Vollinstallation Bootloader und echte Zustände erproben; nicht voraussetzen. Falls das Update bereits bestätigt wurde, kein automatisches Downgrade über die Update-UI; USB-Recovery mit Sicherung erforderlich. Das alte Meshtastic-OTA-Loaderverfahren wird nicht mit diesem Slot-Verfahren gemischt.
Abnahmeliste (am Gerät, vor Verwendung im Notfall):
- T-Deck und Plus LCD: Start, Display, Trackball, Touch, Tastatur, Umlaute; Neustartdialog und lange Meldungen.
- Funk/SOS/Testalarm, Favoriten, 2 Geräte: ACK vs explizites gelesen, Admin-Wechsel über Neustart; WLAN/BLE und GPS.
- Rasterkarte mit WLAN aus, mehrere Zoomstufen, GPS innerhalb und außerhalb.
- Testrelease mit PMU2: korrektes Paket, beschädigter Hash oder Image, gleich/älter, Stromabbruch vor Slotwechsel; danach Testboot, Rollback und erneutes Update/Bestätigung. Erst dann produktive Geräte umstellen.
