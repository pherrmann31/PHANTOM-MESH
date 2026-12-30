# PHANTOM MESH 3.0.2 – Philipp Herrmann

Eigene, nicht offizielle Meshtastic-Firmware für **LILYGO T-Deck / T-Deck Plus mit LCD (ESP32-S3, 16 MB Flash)**.
Das Mesh-Protokoll basiert unverändert auf Meshtastic 2.8.4 / Firmware-Commit 518d1da; deshalb kann in der Meshtastic-App oder in Image-Metadaten weiterhin 2.8.4 erscheinen. PHANTOM-Firmware-Version: 3.0.2.

## Neu in 3.0.2
- Der vorhandene, durch die signierte 3.0.1 bestätigte öffentliche Prüfschlüssel ist als release-public.pem im Projekt enthalten und wird beim Build fest eingebettet. Keine manuelle Schlüsselverwaltung am T-Deck.
- Ein PMU-Paket enthält den unveränderten signed-manifest-V1-Kopf, ECDSA-Signatur und App-Image. Für die Updatesuche wird nur der 536-Byte-Präfix gelesen; bei Installation wird der Header erneut geprüft und die App gestreamt. Altformat nur bei fehlender PMU, nie bei ungültiger PMU.
- GitHub Actions veröffentlicht neue Versionsnummern auf main automatisch: erst Build und Tests, dann separater Signierjob mit Secret, Release als Entwurf, vollständige Assets prüfen, dann Latest. Für Altgeräte zusätzlich die drei bisherigen Dateien.
- Normaler Benutzer kann jederzeit Update prüfen/installieren. Auto-Popup nur auf Home; Admin behält SD und Diagnose. Vor einer Verteilung an Familie Hardwareprüfung durchführen.
- Einmalige Einrichtung: START-HIER-3.0.2.txt. VERSION steuert die im Firmware-Build eingebettete Versionsnummer.

## Aus 2.9.4 übernommen
- Chat: Uhr (wartet), Häkchen (im Mesh gehört), zwei Häkchen (Direkt-ACK bzw. Lesebestätigung), Warnsymbol (Fehler); grüner Rahmen bei expliziter Lesebestätigung, roter bei Fehler, weißer Rahmen bei Funk-ACK. Text wird unverändert angezeigt, auch # und Umlaute. Admin sieht Zeit, bekannte Hops, Signalwerte und ID, Benutzer keine technischen Details. Nur PHANTOM-Geräte mit der Lesefunktion können gelesen explizit bestätigen; Funk-ACK ist keine Lesebestätigung. Ein Kanal-ACK belegt nicht die Zustellung an alle Mitglieder.
- Dialoge: zentrierte, scrollbare Fenster; Neustart/Abbrechen getrennt, längere Meldungen umbrochen.
- Karte: Raster-PMTiles-Header prüfen; im Offline-Modus Archiv-Zoomgrenzen übernehmen und bei Auswahl/Start auf aktuelles GPS im Archiv oder Archiv-Zentrum springen. Die Archivmitte ist **kein** GPS-Fix. Admin-Diagnose zeigt SD, Stile und erkannte Rasterarchive. XYZ-PNG bleibt möglich, dort den Ausschnitt manuell wählen. Online-URL-Einstellungen bleiben.
- Admin → System → Firmware-Update: manuelle Prüfung, SD; Fest eingebetteter Prüfschlüssel, Versions-/Ziel-/Kanal-/Längenprüfung, HTTPS-Zertifikatprüfung, SHA-256, inaktiver OTA-Slot, abschließende ESP-Imageprüfung und Teststart. Der zuletzt verwendete Benutzer-/Adminmodus und bisherige Funktionen bleiben.
- Kein automatischer Firmware-Download und keine automatische Installation am Gerät; keine privaten Schlüssel oder Passwörter im Quellcode.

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
4. Commit/Push. Actions → PHANTOM MESH - LCD build → Run workflow (oder Push auf main). Es werden die exakt festgelegten öffentlichen Upstream-Commits geladen, Patches angewendet, kompiliert und Images geprüft. Nur der main-Releasejob signiert und veröffentlicht nach erfolgreichem Build; PR-Builds haben kein Signing-Secret.
5. Lokal alternativ:
```sh
python -m pip install platformio==6.2.0 cryptography
python setup.py --build
python tools/release.py collect --build checkout/firmware/.pio/build/t-deck-tft --out dist --version 3.0.2
python tests/test_release.py dist/PHANTOM-MESH-TDeck-OTA.bin checkout/firmware/.pio/build/t-deck-tft/partitions.bin 3.0.2
```
Die Quellen sind als kumulative Git-Patches mit gepinnten Upstream-Commits enthalten; es handelt sich nicht um ein bereits ausgechecktes vollständiges SDK. setup.py lädt die Originalquellen, Submodule und den Toolchain-Abhängigkeiten. Lizenztexte und Autorenhinweise bleiben erhalten. HISTORIE-2.9.3.md enthält ältere Details, nicht den aktuellen Prüfstatus. Actions wurden lokal vorbereitet, nicht auf GitHub ausgeführt.

## 4. Einmalige Einrichtung von GitHub Actions
GITHUB-EINMALIG-EINRICHTEN.cmd übernimmt vorhandenen lokalen Schlüssel über die offizielle GitHub CLI als Actions Secret PHANTOM_SIGNING_KEY_B64. Der öffentliche Schlüssel release-public.pem ist im Repository enthalten und darf veröffentlicht werden. Keine private Schlüsseldatei oder Passwort in Repository, SD oder Logs speichern. Nie einen neuen Schlüssel erzeugen, wenn Geräte den alten bereits vertrauen. GitHub-Konto und main schützen, da jeder Workflow mit Secret-Zugriff Releases signieren könnte.
## 5. Updates
START-HIER-3.0.2.txt erklärt Einrichtung und Migration. GitHub Actions erzeugt PMU und drei Altdateien, nutzt genau den öffentlichen Schlüssel im Image, veröffentlicht nur neue Versionen, und schreibt nie ein bestehendes Release um. Nach dem Wechsel genügt VERSION erhöhen und Push. SD: nur die PMU aus dem Release nach /phantom-ota/; Altformat bleibt bei fehlender PMU verfügbar. Der lokal beiliegende Build ist unsigned und darf nicht mit GitHub-Manifestdateien gemischt werden.

## 6. Rollback und Abnahme
App0: 0x10000–0x64ffff; App1: 0x650000–0xc8ffff. Beide 0x640000 = 6.553.600 Byte. OTADATA 0xe000 (8 KiB), NVS 0x9000. Update schreibt ausschließlich in den anderen App-Slot, erst bei gültigem Image und SHA-256 wechselt die Bootpartition.
Der ESP-IDF/Arduino-SDK-Build hat CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE aktiviert. PHANTOM verschiebt Arduino-Autoakzeptanz durch verifyRollbackLater() bis zur manuellen Bestätigung. Nach dem Update Teststart: Funk und Bedienung prüfen, dann „JA, ALLES OK“ einmal drücken. Bei Fehler „PROBLEM: ZURÜCK (LANG)“ lange drücken bzw. vor Bestätigung erneut starten, sofern der installierte Bootloader das Rollback unterstützt. Ein Stromverlust während des Downloads lässt den bisherigen Bootslot aktiv. Ein Reset im unbestätigten Teststart kann zum vorigen Slot zurückführen. Rollback ersetzt keine Datensicherung (NVS/SD werden dadurch nicht zurückgesetzt).
WICHTIG: App-USB-Update aktualisiert den Bootloader nicht. Auf einem Gerät mit unbekanntem Bootloader ist Rollback nicht garantiert. Vor Freigabe mit einem Testgerät und einer bekannten, passenden Vollinstallation Bootloader und echte Zustände erproben; nicht voraussetzen. Falls das Update bereits bestätigt wurde, kein automatisches Downgrade über die Update-UI; USB-Recovery mit Sicherung erforderlich. Das alte Meshtastic-OTA-Loaderverfahren wird nicht mit diesem Slot-Verfahren gemischt.
Abnahmeliste (am Gerät, vor Verwendung im Notfall):
- T-Deck und Plus LCD: Start, Display, Trackball, Touch, Tastatur, Umlaute; Neustartdialog und lange Meldungen.
- Funk/SOS/Testalarm, Favoriten, 2 Geräte: ACK vs explizites gelesen, Admin-Wechsel über Neustart; WLAN/BLE und GPS.
- Rasterkarte mit WLAN aus, mehrere Zoomstufen, GPS innerhalb und außerhalb.
- Testrelease mit echtem privaten Testschlüssel: gültige signierte Aktualisierung; falscher Schlüssel, manipuliertes Manifest und BIN, gleich/älter, Stromabbruch vor Slotwechsel; danach Testboot, Rollback und erneutes Update/Bestätigung. Erst dann produktive Geräte umstellen.
