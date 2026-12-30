# PHANTOM MESH 3.0.3 – Philipp Herrmann

Eigene, nicht offizielle Meshtastic-Firmware für **LILYGO T-Deck / T-Deck Plus mit LCD (ESP32-S3, 16 MB Flash)**.
Das Mesh-Protokoll basiert unverändert auf Meshtastic 2.8.4 / Firmware-Commit 518d1da; deshalb kann in der Meshtastic-App oder in Image-Metadaten weiterhin 2.8.4 erscheinen. PHANTOM-Firmware-Version: 3.0.3.

## Neu in 3.0.3
- Auf ausdrücklichen Wunsch ohne separate digitale Firmware-Signatur, ohne public.pem, ohne eigene Secrets und ohne Schlüsseldialog.
- Ein PMU2-Paket mit Manifest, Ziel, Version, Länge, SHA256 und App-Image. GitHub-HTTPS-Zertifikatsprüfung und erlaubte GitHub-Downloadziele bleiben aktiv. SHA256 ersetzt keinen Herkunftsschutz.
- GitHub Actions baut, prüft und veröffentlicht eine neue VERSION automatisch als Latest. Ein einziges Release-Asset, kein Secret.
- Automatische Home-Prüfung bei WLAN, Benutzerinstallation und SD-Adminweg bleiben erhalten.
- Einmaliger USB-Wechsel aus signaturpflichtigen Vorgängern erforderlich. START-HIER-3.0.3.txt beschreibt gesicherten Wechsel.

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
Admin → GPS/Karte → SD-Karte neu einlesen → Kartenstil wählen → NUR OFFLINE einschalten; Karte öffnen. Falls kein Bild: Datei/Ordnername, gültiges Rasterarchiv, SD (FAT32 oder unterstütztes exFAT), Zoom und Ausschnitt kontrollieren. Vektor-PMTiles und GeoJSON sind keine Rasterkarten. Genauere SD-Anleitung im Ordner SD-Karte.

## 3. GitHub Desktop / vollständiges reproduzierbares Projekt
1. ZIP entpacken; der Ordner mit README-DE.md, setup.py, patches/, VERSION und .github/ ist das Projekt. Git und Python 3.12 installieren.
2. In diesem Ordner ein Terminal öffnen, `git init -b main` ausführen. GitHub Desktop → File → Add local repository → diesen Ordner. Alle Änderungen zum initialen Commit auswählen.
3. Publish repository → Name `PHANTOM-MESH`, Benutzer `pherrmann31`. Für den Geräte-Download muss das Release-Repository öffentlich erreichbar sein. Keine private Konfiguration, privaten Karten oder Schlüssel hochladen.
4. Commit/Push. Actions → PHANTOM MESH - LCD build → Run workflow (oder Push auf main). Es werden die exakt festgelegten öffentlichen Upstream-Commits geladen, Patches angewendet, kompiliert und Images geprüft. Nur der main-Releasejob veröffentlicht nach erfolgreichem Build; PR-Builds können nicht veröffentlichen.
5. Lokal alternativ:
```sh
python -m pip install platformio==6.2.0 cryptography
python setup.py --build
python tools/release.py collect --build checkout/firmware/.pio/build/t-deck-tft --out dist --version 3.0.3
python tests/test_release.py dist/PHANTOM-MESH-TDeck-OTA.bin checkout/firmware/.pio/build/t-deck-tft/partitions.bin 3.0.3
```
Die Quellen sind als kumulative Git-Patches mit gepinnten Upstream-Commits enthalten; es handelt sich nicht um ein bereits ausgechecktes vollständiges SDK. setup.py lädt die Originalquellen, Submodule und den Toolchain-Abhängigkeiten. Lizenztexte und Autorenhinweise bleiben erhalten. HISTORIE-2.9.3.md enthält ältere Details, nicht den aktuellen Prüfstatus. Actions wurden lokal vorbereitet, nicht auf GitHub ausgeführt.

## 4. GitHub
Keine Schlüsselerstellung oder Signatur. Nach Übernahme ins bestehende Repository: Commit und Push. GitHub Actions nutzt den automatisch bereitgestellten GITHUB_TOKEN mit Contents write nur im Releasejob.
## 5. Updates
START-HIER-3.0.3.txt erklärt die einmalige USB-Migration und den Betrieb. Ein signaturpflichtiges Altgerät akzeptiert PMU2 nicht. Nach Wechsel genügt VERSION erhöhen und Push. SD: nur PHANTOM-MESH-UPDATE.pmu aus dem vertrauenswürdigen Release nach /phantom-ota/. Keine separate Authentisierung der Firmware – kompromittierte GitHub-Releases oder manipulierte SD-Pakete können neue Prüfsummen enthalten.

## 6. Rollback und Abnahme
App0: 0x10000–0x64ffff; App1: 0x650000–0xc8ffff. Beide 0x640000 = 6.553.600 Byte. OTADATA 0xe000 (8 KiB), NVS 0x9000. Update schreibt ausschließlich in den anderen App-Slot, erst bei gültigem Image und SHA-256 wechselt die Bootpartition.
Der ESP-IDF/Arduino-SDK-Build hat CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE aktiviert. PHANTOM verschiebt Arduino-Autoakzeptanz durch verifyRollbackLater() bis zur manuellen Bestätigung. Nach dem Update Teststart: Funk und Bedienung prüfen, dann „JA, ALLES OK“ einmal drücken. Bei Fehler „PROBLEM: ZURÜCK (LANG)“ lange drücken bzw. vor Bestätigung erneut starten, sofern der installierte Bootloader das Rollback unterstützt. Ein Stromverlust während des Downloads lässt den bisherigen Bootslot aktiv. Ein Reset im unbestätigten Teststart kann zum vorigen Slot zurückführen. Rollback ersetzt keine Datensicherung (NVS/SD werden dadurch nicht zurückgesetzt).
WICHTIG: App-USB-Update aktualisiert den Bootloader nicht. Auf einem Gerät mit unbekanntem Bootloader ist Rollback nicht garantiert. Vor Freigabe mit einem Testgerät und einer bekannten, passenden Vollinstallation Bootloader und echte Zustände erproben; nicht voraussetzen. Falls das Update bereits bestätigt wurde, kein automatisches Downgrade über die Update-UI; USB-Recovery mit Sicherung erforderlich. Das alte Meshtastic-OTA-Loaderverfahren wird nicht mit diesem Slot-Verfahren gemischt.
Abnahmeliste (am Gerät, vor Verwendung im Notfall):
- T-Deck und Plus LCD: Start, Display, Trackball, Touch, Tastatur, Umlaute; Neustartdialog und lange Meldungen.
- Funk/SOS/Testalarm, Favoriten, 2 Geräte: ACK vs explizites gelesen, Admin-Wechsel über Neustart; WLAN/BLE und GPS.
- Rasterkarte mit WLAN aus, mehrere Zoomstufen, GPS innerhalb und außerhalb.
- Testrelease mit PMU2: korrektes Paket, beschädigter Hash oder Image, gleich/älter, Stromabbruch vor Slotwechsel; danach Testboot, Rollback und erneutes Update/Bestätigung. Erst dann produktive Geräte umstellen.
