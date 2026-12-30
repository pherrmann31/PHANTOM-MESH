# PHANTOM MESH 2.9.5 – Philipp Herrmann

Eigene, nicht offizielle Meshtastic-Firmware für **LILYGO T-Deck / T-Deck Plus mit LCD (ESP32-S3, 16 MB Flash)**.
Das Mesh-Protokoll basiert unverändert auf Meshtastic 2.8.4 / Firmware-Commit 518d1da; deshalb kann in der Meshtastic-App oder in Image-Metadaten weiterhin 2.8.4 erscheinen. PHANTOM-Firmware-Version: 2.9.5.

## Neu in 2.9.5 (OTA-Betatest)
- Home: Benutzer: [eigener langer Gerätename]. Der Kurzname ist der Fallback, bei fehlendem Namen steht „Nicht benannt“. Sehr lange Namen werden durch Auslassungspunkte begrenzt; das vollständige Logo bleibt erhalten.
- Version 2.9.5 für den Test vom Stand 2.9.4; keine neuen Änderungen am OTA-Protokoll oder Layout der Partitionen.
- Für den ersten GitHub-Test die Datei START-HIER-OTA-TEST.txt lesen; auf Windows bereitet OTA-TEST-VORBEREITEN.cmd die lokal signierten Dateien vor.
- Das OTA-Image in dist/ ist zunächst unsigniert und wird durch .gitignore vom normalen Commit ausgeschlossen.

## Aus 2.9.4 übernommen
- Chat: Uhr (wartet), Häkchen (im Mesh gehört), zwei Häkchen (Direkt-ACK bzw. Lesebestätigung), Warnsymbol (Fehler); grüner Rahmen bei expliziter Lesebestätigung, roter bei Fehler, weißer Rahmen bei Funk-ACK. Text wird unverändert angezeigt, auch # und Umlaute. Admin sieht Zeit, bekannte Hops, Signalwerte und ID, Benutzer keine technischen Details. Nur PHANTOM-Geräte mit der Lesefunktion können gelesen explizit bestätigen; Funk-ACK ist keine Lesebestätigung. Ein Kanal-ACK belegt nicht die Zustellung an alle Mitglieder.
- Dialoge: zentrierte, scrollbare Fenster; Neustart/Abbrechen getrennt, längere Meldungen umbrochen.
- Karte: Raster-PMTiles-Header prüfen; im Offline-Modus Archiv-Zoomgrenzen übernehmen und bei Auswahl/Start auf aktuelles GPS im Archiv oder Archiv-Zentrum springen. Die Archivmitte ist **kein** GPS-Fix. Admin-Diagnose zeigt SD, Stile und erkannte Rasterarchive. XYZ-PNG bleibt möglich, dort den Ausschnitt manuell wählen. Online-URL-Einstellungen bleiben.
- Admin → System → Firmware-Update: manuelle Prüfung Stable, Beta, SD; Signatur-Pinning, Versions-/Ziel-/Kanal-/Längenprüfung, HTTPS-Zertifikatprüfung, SHA-256, inaktiver OTA-Slot, abschließende ESP-Imageprüfung und Teststart. Der zuletzt verwendete Benutzer-/Adminmodus und bisherige Funktionen bleiben.
- Kein automatischer Download oder Update; keine privaten Schlüssel oder Passwörter im Quellcode.

## 1. Erster USB-Start
Sichert Konfiguration, Kanäle und SD-Daten. Gerät laden. Nur LCD-Modelle mit 16 MB. Für Geräte, die bereits PHANTOM 2.9.3 mit der unveränderten App0-Belegung betreiben: im [Meshtastic Web Flasher](https://flasher.meshtastic.org/) T-Deck (Touch/LCD) wählen, lokale USB-update.bin laden, kein Full Erase. Falls der Flasher keine eigene Datei anbietet, nicht versehentlich die Standardfirmware flashen; alternative USB-Anleitung im Flashpaket.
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
4. Commit/Push. Actions → PHANTOM MESH - LCD build → Run workflow (oder Push auf main). Es werden die exakt festgelegten öffentlichen Upstream-Commits geladen, Patches angewendet, kompiliert und Images geprüft. Kein automatischer Release. Die Build-Artefakte müssen heruntergeladen und bewusst freigegeben werden.
5. Lokal alternativ:
```sh
python -m pip install platformio==6.2.0 cryptography
python setup.py --build
python tools/release.py collect --build checkout/firmware/.pio/build/t-deck-tft --out dist --version 2.9.5
python tests/test_release.py dist/PHANTOM-MESH-TDeck-OTA.bin checkout/firmware/.pio/build/t-deck-tft/partitions.bin 2.9.5
```
Die Quellen sind als kumulative Git-Patches mit gepinnten Upstream-Commits enthalten; es handelt sich nicht um ein bereits ausgechecktes vollständiges SDK. setup.py lädt die Originalquellen, Submodule und den Toolchain-Abhängigkeiten. Lizenztexte und Autorenhinweise bleiben erhalten. HISTORIE-2.9.3.md enthält ältere Details, nicht den aktuellen Prüfstatus. Actions wurden lokal vorbereitet, nicht auf GitHub ausgeführt.

## 4. Einmalig eigenen Release-Schlüssel erzeugen
Auf vertrauenswürdigem PC, **außerhalb** des Repo-Ordners:
```sh
python -m pip install cryptography
python tools/release.py keygen --out-dir ../PHANTOM-PRIVAT
```
Wähle ein starkes Passwort und sichere den verschlüsselten private.pem und das Passwort separat. NIEMALS private.pem, Passwort oder GitHub-Token in GitHub/Actions/Chat/SD hinterlegen. Nur public.pem auf eine eigene vertrauenswürdige SD nach /phantom-ota/public.pem kopieren. T-Deck: Admin → System → Firmware-Update → SCHLÜSSEL SD lange drücken. Schlüssel wird einmalig in NVS gespeichert. Entferne anschließend public.pem von der SD. Es gibt keinen automatischen Schlüsselwechsel; Verlust des privaten Schlüssels erfordert kontrollierte Neuinitialisierung/Neuflash mit Sicherung. Kein Secure Boot oder hardware-erzwungenes Anti-Rollback; physischer Zugriff / manipulierte Erstinstallation liegt außerhalb des Schutzmodells.

## 5. Nächstes Update über GitHub
2.9.4 ist die USB-Basis für den ersten OTA-Test mit 2.9.5. Auf dem Gerät 2.9.4 muss der eigene öffentliche Schlüssel eingerichtet sein. Die Firmware lehnt gleiche und ältere Versionsnummern ab. Für 2.9.6+ müssen VERSION und die entsprechenden Branding- und OTA-Versionsmarker in den Quellen samt Patches konsistent aktualisiert werden. Versionsnummer nicht nur im Manifest ändern.
Dann auf deinem PC aus dem Projektordner (Beispiel für zukünftige **tatsächlich gebaute** 2.9.6):
```sh
python tools/release.py sign --bin dist/PHANTOM-MESH-TDeck-OTA.bin --version 2.9.6 --channel stable --key ../PHANTOM-PRIVAT/private.pem --out signed
python tools/release.py verify --dir signed --version 2.9.6 --channel stable --key ../PHANTOM-PRIVAT/public.pem
```
GitHub → pherrmann31/PHANTOM-MESH → Releases → Draft new release → Tag v2.9.6 → als Latest veröffentlichen. Die drei **unverändert benannten** Assets aus signed/ anhängen:
- PHANTOM-MESH-TDeck-OTA.bin
- phantom.manifest
- phantom.sig

Beta: separater Build mit neuer Versionsnummer, signieren mit --channel beta, Release als Pre-release mit Tag **beta**; dieselben drei Asset-Namen. Stable verwendet releases/latest/download; Beta releases/download/beta. Keine gemischten Assets aus unterschiedlichen Builds. Signatur ist DER ECDSA P-256 über den exakten Manifest-Byteinhalt (SHA-256); Manifest bindet Kanal, Ziel, Version, Länge, SHA-256 der BIN. TLS vertraut dem ESP-IDF-CA-Bundle; gültige Uhrzeit/WLAN erforderlich. Fehlende/ungültige Signatur oder ungültiger Hash werden abgelehnt. Kein Abschalten der TLS-Prüfung.
Gerät → Admin → System → Firmware-Update → STABLE oder BETA prüfen → INSTALLIEREN lange drücken. Ein aktuell eingelegter Schlüssel ist keine Erlaubnis für unsigned Updates.

Offline: alle drei signierten Release-Assets in /phantom-ota/ kopieren, SD PRÜFEN, installieren. Keine WLAN-Verbindung nötig. Nur signierte, neuere App-Datei.

## 6. Rollback und Abnahme
App0: 0x10000–0x64ffff; App1: 0x650000–0xc8ffff. Beide 0x640000 = 6.553.600 Byte. OTADATA 0xe000 (8 KiB), NVS 0x9000. Update schreibt ausschließlich in den anderen App-Slot, erst bei gültigem Image und SHA-256 wechselt die Bootpartition.
Der ESP-IDF/Arduino-SDK-Build hat CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE aktiviert. PHANTOM verschiebt Arduino-Autoakzeptanz durch verifyRollbackLater() bis zur manuellen Bestätigung. Nach dem Update Teststart: prüfen, dann im Admin-System-Update BESTÄTIGEN lange drücken. Bei Fehler ROLLBACK lange drücken bzw. vor Bestätigung erneut starten, sofern der installierte Bootloader das Rollback unterstützt. Ein Stromverlust während des Downloads lässt den bisherigen Bootslot aktiv. Ein Reset im unbestätigten Teststart kann zum vorigen Slot zurückführen. Rollback ersetzt keine Datensicherung (NVS/SD werden dadurch nicht zurückgesetzt).
WICHTIG: App-USB-Update aktualisiert den Bootloader nicht. Auf einem Gerät mit unbekanntem Bootloader ist Rollback nicht garantiert. Vor Freigabe mit einem Testgerät und einer bekannten, passenden Vollinstallation Bootloader und echte Zustände erproben; nicht voraussetzen. Falls das Update bereits bestätigt wurde, kein automatisches Downgrade über die Update-UI; USB-Recovery mit Sicherung erforderlich. Das alte Meshtastic-OTA-Loaderverfahren wird nicht mit diesem Slot-Verfahren gemischt.
Abnahmeliste (am Gerät, vor Verwendung im Notfall):
- T-Deck und Plus LCD: Start, Display, Trackball, Touch, Tastatur, Umlaute; Neustartdialog und lange Meldungen.
- Funk/SOS/Testalarm, Favoriten, 2 Geräte: ACK vs explizites gelesen, Admin-Wechsel über Neustart; WLAN/BLE und GPS.
- Rasterkarte mit WLAN aus, mehrere Zoomstufen, GPS innerhalb und außerhalb.
- Testrelease mit echtem privaten Testschlüssel: gültige signierte Aktualisierung; falscher Schlüssel, manipuliertes Manifest und BIN, gleich/älter, Stromabbruch vor Slotwechsel; danach Testboot, Rollback und erneutes Update/Bestätigung. Erst dann produktive Geräte umstellen.
