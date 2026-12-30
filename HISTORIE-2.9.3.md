# PHANTOM MESH 2.9.3 – FAMILY EDITION | Philipp Herrmann

Inoffizieller Custom-Build für LILYGO T-Deck / T-Deck Plus mit 320×240 LCD und Meshtastic MUI. Nicht für T-Deck Pro (E-Ink). PHANTOM 2.9.3 ist die eigene Release-Bezeichnung; die zugrunde liegende Meshtastic-Firmware ist weiterhin 2.8.4.518d1da (Alpha), samt gepinnter Device-UI. Die Funkprotokollversion und Sicherheitsmechanismen bleiben unverändert.

## Neu in 2.9.3 – Benutzer- und Administratorbetrieb

Die gewählte Betriebsart bleibt im NVS über Neustarts erhalten. In SETUP **MODUS: BENUTZER > ADMIN** wählen; in ADMIN **MODUS: BENUTZER**. Bei aktiviertem Admin-PIN bleibt die gewählte Admin-Betriebsart gespeichert, aber die administrativen Bedienelemente bleiben bis zur PIN-Eingabe gesperrt (auch nach der Bildschirmsperre). Ohne PIN wird der letzte Modus direkt wiederhergestellt. Der PIN ist keine vollständige Zugriffskontrolle für externe Schnittstellen.

| Reiter | Benutzer | Administrator |
|---|---|---|
| Home | Logo, Nachrichten, Knoten, GPS, Uhrzeit | Gleiches Dashboard plus technische Statuskarten |
| Karte | Bestehende Karte, Positionen, Treffpunkte | Zusätzlich GPS-/SD-/Offline-Status, Karteneinstellungen im Admin-Bereich, bestehende Kartendiagnose |
| Knoten | Favoriten zuerst, einfache Liste mit Name/Akku/zuletzt gesehen | Favoriten bearbeiten, Messdaten und Filter |
| Chat | Text und verständlicher Zustellstatus | Zusätzlich gemessene ACK-Antwortzeit, ACK-/Empfangs-Hops, Signalwerte, Relay-Kennung, Nachrichten-ID und ggf. Zeit der Lesebestätigung |
| SOS | Status, Alarm, Testalarm, GPS, Familienübersicht, freie Tasten | Zusätzlich Zugriff auf Familienkonfiguration |
| Einstellungen | Anzeige/Sprache, Benachrichtigungen, Moduswechsel, Geräteinformationen, Neustart | Fachmenüs für Funk/Kanäle, Netzwerk, GPS/Karte, Familie/SOS, Gerät/Anzeige, Sicherheit, Knoten/Favoriten, System/SD, Diagnose |

Die vorhandenen Originaldialoge und Bedienelemente bleiben erhalten; die Listen sind aufgrund des 320×240-Displays scrollbar. Kartendaten und Außentests sind nicht Bestandteil des Builds. WLAN und Bluetooth sind in ADMIN > NETZWERK. Der öffentliche Bluetooth-Schnellzugriff wurde entfernt.

### Favoriten
Als Administrator den gewünschten Knoten in der Knotenliste antippen/auswählen, anschließend ADMIN > KNOTEN/FAVORITEN > FAVORIT SETZEN (GEWÄHLT) bzw. FAVORIT ENTFERNEN (GEWÄHLT). Bis zu 32 Knoten-IDs werden je Gerät im NVS gespeichert; bekannte Favoriten bleiben auch bei Filterung an erster Stelle. Der Benutzer sieht die Favoriten, aber keine technischen Filter. Ein Favorit ist weder ein Beleg für Erreichbarkeit noch ein Mechanismus zum Entdecken unbekannter Knoten.

### Nachrichtenstatus und Details
„Weitergeleitet“ bei einer Gruppen-/Kanalnachricht steht für eine Funkbestätigung, nicht für den Empfang bei sämtlichen Empfängern. Bei Direktnachrichten bedeutet eine passende Quittung „Empfang bestätigt“. „Gelesen bestätigt“ wird erst mit einer ausdrücklichen Rückmeldung angezeigt. Dazu eine empfangene Live-Nachricht auf einem privat verschlüsselten Familienkanal oder im Direktchat eines Favoriten antippen. Die Geräte müssen Senden erlauben; für zuverlässige Interpretation dieses Rückmeldeformats PHANTOM 2.9.3 auf beiden Geräten einsetzen. Andere Clients können den kurzen technischen Rückmeldetext anzeigen. Pro Nachricht werden bis zu acht unterschiedliche bestätigende Knoten erfasst. Kein automatischer Lesestatus oder Beleg dafür, dass jeder Angehörige die Nachricht erhalten hat.

Die Admin-Ansicht zeigt die Zeit vom Einreihen zum Senden bis zum ACK, nicht die unbekannte reine Laufzeit zum Empfänger. ACK-Hops betreffen den Rückweg; Empfangs-Hops und RSSI/SNR stammen aus verfügbaren Paketdaten. Die Relay-Kennung ist ein Teilwert, keine vollständige Knoten-ID. Eine exakte historische Funkroute ist nicht rekonstruierbar; die vorhandene separate Trace-Route-Diagnose bleibt verfügbar. Unbekannte Werte werden nicht erfunden. Die erweiterten Details und Lesebestätigungen sind Laufzeitdaten im RAM – nach einem Neustart bleiben die normalen gespeicherten Nachrichten erhalten, nicht diese Zusatzdaten.

### Testalarm
SOS > TESTALARM, die Vorschau prüfen und SENDEN wählen. Die Nachricht enthält [TEST], den Übungshinweis „kein Notfall“ sowie eine Test-ID. Teilnehmer bestätigen unter SOS > FAMILIE | ALARME & STATUS mit TEST BESTÄTIGEN. Test-Rückmeldungen sind separat, ein echter Alarm bleibt vorrangig. Die Übung löst nicht die dringliche Alarmansicht aus; normale Chat-Benachrichtigungen können je nach Einstellung dennoch ertönen. Kanal 2 bleibt variabel benennbar und unverändert. Kein automatischer Alarm an Behörden.

### Hinweise zur Installation
App-Update auf vorhandener kompatibler T-Deck-LCD-Firmware ohne Full Erase. Vorher sichern. PIN, Modus, Favoriten, Testalarm und Empfangsstatus vor dem Familienbetrieb mit zwei echten Geräten überprüfen.

## Historische Änderungen (soweit nicht oben ersetzt)

## Neu in 2.9.2

- Deutsche PHANTOM-Menü- und Hinweistexte sowie SOS-Standardnachrichten mit echten UTF-8-Umlauten (u. a. ZURÜCK, KANÄLE, GERÄT, ALARM AUSLÖSEN, GELESEN BESTÄTIGEN, Schlüssel und Rückmeldung). Das gilt für die eigenen PHANTOM-Texte; die Meshtastic-Sprachauswahl bleibt unverändert. Kein Eingriff in Benutzertexte, Kanalschlüssel, Funkparameter oder Protokollpräfixe.
- LVGL-Regressionstest prüft die tatsächlichen sichtbaren Beschriftungen, deutsche Tastatureingabe und die nicht als Platzhalter gerenderten Glyphen aller vier gebündelten Schriftgrößen (12, 14, 16, 20).
- Das Design, die Familien-/SOS-Funktionen, manueller Blackout und der Funktionsumfang von 2.9.1 bleiben erhalten. Keine Änderung der Knotenerkennung in dieser Sprachkorrektur.

## Beibehalten aus 2.9.1

- Konsequente Markenoberfläche: Neon-Grün (#2cff05), Schwarz, Weiß und neutrale Grautöne, auffällige Kopfzeilen, klare ausgewählte Navigation, neue Home-Karten und vereinheitlichte SOS-, Chat- und Admin-Bedienflächen. Das vollständige PHANTOM-Logo bleibt sichtbar. Kartenkacheln behalten ihre geografischen Farben.
- Auto-Blackout vollständig entfernt (Menü und automatische Erkennungslogik). Nur der manuell gewählte Blackout-Energiesparmodus bleibt. Ein vorher gespeicherter Auto-Blackout-Wert wird ignoriert und beim Speichern bereinigt; Treffpunkte und SD-Profil-Format bleiben kompatibel.
- Separaten Dorfchat-Einstieg entfernt, ohne vorhandene Kanäle, Schlüssel oder Nachrichten zu löschen. Familienchat bleibt der zweite Kanal; normale Kanäle sind weiterhin über die vorgesehenen Chat-/Admin-Funktionen verfügbar.
- Funkquittung und Fehler werden zusätzlich mit Text an der Chatblase angezeigt, damit Status nicht allein von Farbtönen abhängen. Funk-ACK bedeutet nicht, dass die Nachricht gelesen wurde.

## Beibehalten aus 2.9.0 – BLACKOUT EDITION

- **Admin → Netzwerk → Bluetooth: AN/AUS (Neustart)** neben WLAN. Beim Einschalten startet der native BLE-Programmiermodus mit neuer PIN; dabei wird WLAN deaktiviert. Zum Ausschalten im Programmiermodus die Schaltfläche BLUETOOTH BEENDEN benutzen. Kein gleichzeitiger normaler MUI- und Bluetooth-Programmierbetrieb. Der Benutzer-Schnellzugriff entfällt ab 2.9.3.
- **SOS → FAMILIE | ALARME & STATUS** (SOS-Reiter nach unten scrollen): eingehende HILFE-, NOTFALL- und ALARM-Nachrichten auf dem variabel benannten Kanal 2 werden in einer auffälligen neongrünen Alarmansicht zusammen mit dem Absender angezeigt. Wenn das Gerät gerade in einem Einstellungsdialog oder Admin ist, erscheint stattdessen ein Hinweis; die Sperre wird nicht aufgehoben. Vorhandene Klingelton-Einstellungen und Kanal-Stummschaltung gelten auch für Familienalarme. Alarme werden als Bell-Ereignisse an Meshtastics vorhandene Benachrichtigungslogik weitergegeben; ein Signalton erfordert aktivierte und passende Ton-/Buzzer-Einstellungen.
- Die neue Version ergänzt beim Versand über SOS eine zufällige Alarm-ID. Der Empfänger muss GELESEN BESTÄTIGEN ausdrücklich wählen; nur passende Rückmeldungen zum letzten selbst ausgelösten Alarm werden als gelesen gezählt, nicht die LoRa-Funkquittung. Zu beiden Seiten PHANTOM 2.9.x verwenden. Andere Meshtastic-Geräte empfangen weiterhin den lesbaren Alarmtext. Historische Nachrichten lösen beim Start keinen neuen Alarm aus. Eingehende Alarme (maximal acht im Arbeitsspeicher), Rückmeldungen und bestätigte Alarm-IDs sind nicht neustartfest; die ursprünglichen Nachrichten bleiben in der normalen Chathistorie. Bei mehr als acht gleichzeitig offenen Einträgen gelten die Prioritätsregeln von 2.9.3: ein Test überschreibt keinen echten Alarm; der älteste geeignete Eintrag kann überschrieben werden.
- Familienübersicht: am zweiten Kanal erkannte Knoten und Absender von Familienstatusmeldungen, zuletzt bekannte Akkudaten und Empfangsalter (wenn Uhrzeit gültig), zuletzt empfangener Status, explizite Lesebestätigung. Maximal 24 angezeigte Knoten, keine Zugangsliste; Kanalmitgliedschaft und Absender allein sind kein kryptografischer Identitätsnachweis. Ein unbekannter oder alter Wert ist keine aktuelle Erreichbarkeitszusage. Sicherstellen, dass Kanal 2 auf beiden Geräten eingerichtet ist und einen eigenen zufälligen Schlüssel besitzt; Funkkanal und Modem-Preset passend konfigurieren.
- **Blackout-Modus** im SOS-Reiter: reduziert die Bildschirmhelligkeit auf höchstens 25 % und das Display-Timeout auf höchstens 20 Sekunden; beim Ausschalten werden die normalen UI-Einstellungen wieder wirksam. Funkbetrieb bleibt unverändert. Ausschließlich manuell aktivierbar.
- Drei **Treffpunkte**: Admin → Familie/SOS → TREFFPUNKT 1/2/3 / GPS SPEICHERN. Speichert die letzte bekannte eigene GPS-Position lokal; erst nach einem aktuellen Fix am tatsächlich vereinbarten Ort speichern. Jeder Punkt kann durch erneutes Speichern ersetzt werden. In der Familienübersicht nach unten scrollen: TREFFPUNKT führt zur Karte und zeigt den lokal gespeicherten Punkt T1/T2/T3. Die Treffpunkte sind nicht automatisch offizielle Notfalltreffpunkte und werden nicht per Funk verteilt. Bei fehlendem GPS kann das Profil eines anderen Geräts übernommen werden.
- **Profil auf SD** unter Admin → Familie/SOS: speichert Alarmtext, freie Tasten und drei Treffpunkte in /phantom-family.dat. PROFIL LADEN länger drücken, um diese Daten zu übernehmen; Dateigröße, Formatversion und Prüfsumme werden überprüft. Kein Export von WLAN-Zugangsdaten, PIN, Knotenidentität oder Funk-/Kanalschlüsseln. Die SD-Datei enthält die Treffpunkte und Texte im Klartext und sollte daher nur an gewünschte Empfänger weitergegeben werden. Export überschreibt die bisherige Profildatei, Import ersetzt das bisherige Familienprofil. Die Integritätsprüfung ist nicht kryptografisch.
- Offline-Kartenbereich: **Fluorn-Winzeln + 30 km Radius**. SD-Kartenvorbereitung mit GeoJSON und Anleitung im Ordner SD-Karte, echte Rasterkartendaten werden separat benötigt. Der automatische Download in der Browser-Sitzung war nicht möglich. Kein Google-Maps- oder OpenStreetMap-Massendownload aus der öffentlichen Standard-Tile-API. Ein geeigneter Anbieter ist https://download.tiles.coalition.space/ (Raster-PMTiles; Zoom 8–15 für die Umgebung). Offline-Stil auf SD und ohne WLAN testen.
- Diese Firmware ist ein ergänzendes Familien-Kommunikationsmittel, kein geprüftes Rettungs- oder Warnsystem und kein Ersatz für die 112. Vor Nutzung in einem Ernstfall alle Funktionen auf zwei echten, korrekt konfigurierten Geräten mit ausdrücklich als Test gekennzeichneten Nachrichten prüfen.

## Beibehalten aus 2.8.11 – Bluetooth-Erkennung und deutsche Bildschirmtastatur

- Fehlerbild: Bluetooth-Kopplungs-PIN ist auf dem T-Deck sichtbar, aber Smartphone und Webclient finden das Gerät nicht. Die PIN bestätigte zuvor nur die aktivierte Konfiguration, nicht den Zustand des BLE-Advertisings.
- Korrekturen am eigentlichen ESP32-S3-Firmwarekern: WLAN wird mit Aktivieren der Bluetooth-Programmierung im selben Konfigurationsschreibvorgang ausgeschaltet. Ein alter widersprüchlicher WLAN/Bluetooth-Wert wird beim Start behoben, bevor Bluetooth-Speicher freigegeben werden kann. Die WLAN-Zugangsdaten bleiben erhalten.
- BLE-Host-Ressourcen werden im Bluetooth-Modus vor der TFT-Initialisierung reserviert. Services und Werbung starten später am vorgesehenen Punkt. Die vollständige Meshtastic-Service-UUID wird ausdrücklich in das BLE-Advertising geschrieben und der Gerätename in die Scan-Response; bei fehlerhafter oder unterbrochener Werbung versucht der Thread die Anzeige nach einem begrenzten Intervall erneut.
- Neuer Status auf der Bluetooth-Ansicht (mit Kopplungs-PIN, Gerätename und Beenden): STARTET, SUCHBAR (BLE-Stack meldet aktives Advertising), VERBUNDEN (BLE-Link), SUCHE STARTET NEU oder BLUETOOTH-FEHLER. SUCHBAR allein beweist nicht, dass ein bestimmtes Handy tatsächlich empfängt. Bei weiterhin fehlender Sichtbarkeit bitte den Status und den seriellen Start-Log mitteilen. Die Änderungen adressieren plausible Ursachen; die exakte Ursache auf dem Nutzergerät ist ohne Hardware/Log nicht bestätigt.
- QWERTZ-Bildschirmtastatur: ä, ö, ü und ß direkt im Kleinbuchstabenmodus, Ä, Ö, Ü und ß im Großbuchstabenmodus (ABC). Die Ziffern- und Sonderzeichenseite bleibt vorhanden. Font-Fallback erhält die Tastatur-Symbole. Das physische T-Deck-Tastaturlayout wird nicht umprogrammiert.
- Der Chat begrenzt Text beim Senden auf 220 UTF-8-Bytes (Umlaute belegen je zwei Bytes); zu lange Texte werden nicht abgeschickt oder abgeschnitten, der Entwurf bleibt zum Kürzen erhalten.
- Native LVGL-Tests fügen die sieben Umlaut-/Eszett-Zeichen über die tatsächlichen Tastaturereignisse ein, prüfen UTF-8-Bytes, Löschen, Moduswechsel und die Glyphen. Kein echter LoRa-, BLE-, WLAN- oder Tastatur-Hardwaretest.

## Historisch: 2.8.10 – Bluetooth-Programmiermodus (öffentlicher Zugang ab 2.9.3 entfernt)

- Früher direkt unter SETUP → BLUETOOTH STARTEN, ohne Admin-PIN; seit 2.9.3 ausschließlich im Admin-Netzwerkmenü. Die Bestätigungsseite erklärt den Neustart und das Abschalten von WLAN. Erst BLUETOOTH-MODUS STARTEN löst die Umschaltung aus.
- Der native Meshtastic-Programmiermodus aktiviert Bluetooth mit neu generiertem sechsstelligen Kopplungscode. Der Code steht nach dem Neustart auf dem T-Deck. In der Meshtastic-App am Handy das Gerät auswählen und koppeln.
- Die native MUI ist in diesem Modus nicht normal bedienbar; die Bluetooth-Programmieransicht zeigt den Gerätenamen, Funkstatus und die Kopplungs-PIN und eine deutlich beschriftete Schaltfläche BLUETOOTH BEENDEN. Antippen schaltet Bluetooth ab und startet das Gerät zurück in die MUI.
- WLAN bleibt nach dem Beenden wie beim nativen Programmiermodus deaktiviert und muss bei Bedarf unter ADMIN → NETZWERK wieder eingeschaltet werden. WLAN-Zugangsdaten werden dabei nicht gelöscht. Offline-Karten bleiben gespeichert.
- Der Wechsel ist nicht für einen laufenden Notfall gedacht. Vor dem Familienbetrieb zu zweit auf echten Geräten testen. Der Admin-PIN schützt weiterhin nur die lokale Admin-Menüführung und ersetzt nicht die Bluetooth-Kopplung.

## Beibehalten aus 2.8.9 – thematische Einstellungsstruktur

Der normale SETUP-Bereich enthält Anzeige/Sprache, Benachrichtigungen, den Moduswechsel, Geräteinformationen und Neustart. Alle erweiterten Einstellungen sind ihren Fachbereichen zugeordnet und die bisherigen originalen Einstellungsdialoge bleiben erhalten. Die Untermenüs sind scrollbar; ZURÜCK führt zum jeweiligen übergeordneten Menü.

| Admin-Untermenü | Inhalt |
|---|---|
| Funk / Kanäle | Region, Modem-Preset, Rolle, Kanäle und Schlüssel, Funk-Sende-Schalter, Kanalchat-Liste |
| Netzwerk | WLAN-Zugangsdaten, WLAN an/aus, Bluetooth an/aus, MQTT, Dateitransfer (FTP) |
| GPS / Karte | GPS an/aus, Nur Offline, Kartenstil, GPS-/Karten-URL-Einstellungen, SD-Karten neu einlesen |
| Familie / SOS | Direkter Zugang zu den Einstellungen für Kanal 2 (Name variabel), Alarmtext, Namen und Texte der beiden Zusatztasten, Treffpunkte, SD-Profil |
| Gerät / Anzeige | Helligkeit, Bildschirm-Timeout, Theme, Sprache, Benutzername, Kontakt-QR, Eingabe, Kalibrierung |
| Sicherheit | Admin-PIN an/aus, PIN ändern, unabhängige Bildschirmsperre |
| Knoten / Favoriten | Knotenliste, Filter, Hervorhebung, Favorit setzen/entfernen |
| System / SD | Backup/Restore, SD einlesen, SD-Wartung (lang drücken), Neustart/Ausschalten, Konfigurations-Reset, Informationen |
| Diagnose | Technischer Status, RAM-Anzeige, Mesh Detector, Signal Scanner, Trace Route, Neighbor-Liste, Statistik, Packet Log |

Die Anzeige- und Benachrichtigungsoptionen für Familienmitglieder bleiben zugänglich, ohne Administrator zu öffnen. Erweitertes Gerätemanagement wird in derselben Anzeige-Seite nur für den Admin sichtbar. Die originale Zeitzonen-Schaltfläche ohne implementierte Funktion bleibt wie bisher verborgen. Hardwareabhängige Menüpunkte werden nur angezeigt, wenn verfügbar. Es werden keine bestehenden Funk-, Kanal-, WLAN- oder Familienwerte automatisch geändert. PHANTOM-Familienkonfiguration kommt in einem zusammenhängenden Untermenü; der Kanal bleibt der zweite angezeigte Kanal, unabhängig vom Namen.

## Beibehalten aus 2.8.8

- Untere Navigation: HOME, KARTE, KNOTEN, CHAT, SOS und SETUP. Das 320×240-LCD wird über der Leiste in voller Breite genutzt. Der separate technische Kanalreiter bleibt im Admin-Menü; die Knotenliste ist normal zugänglich.
- Home zeigt nur die vier Familieninfos Nachrichten, Knoten, GPS-Position und Uhrzeit (bei nicht verfügbarer Uhrzeit Laufzeit) plus vollständiges PHANTOM-Logo. Die technischen Statuskarten bleiben über ADMIN → DIAGNOSE → TECHNISCHER STATUS erreichbar. Globaler Akkustatus bleibt erhalten.
- Chatliste mit Schnellzugriff zum variabel benannten zweiten Kanal, Karten für Unterhaltungen und abgerundeten Nachrichtenblasen; bestehende Chat-Funktionen und Zustellstatus bleiben erhalten.
- SOS: drei Statusoptionen, separater Familienalarm, Position, Familienchat und zwei individuell belegbare Tasten. Nach Auswählen eines Textes erscheint eine kompakte Vorschau mit GPS-Option und SENDEN/ABBRECHEN. Kein Versand bei der ersten Auswahl.
- Admin-PIN ist voreingestellt AUS, auch beim Upgrade von 2.8.7. ADMIN → SICHERHEIT → ADMIN-PIN: AUS wählen, dann eine sechsstellige PIN zweimal eingeben, um den Schutz einzuschalten. Im entsperrten Admin die gleiche Schaltfläche erneut wählen, um ihn auszuschalten. Der Zustand bleibt über Neustarts gespeichert. Bestehende unabhängige Meshtastic-Bildschirmsperre bleibt unverändert. PIN schützt die lokale Menüführung vor versehentlichen Änderungen, nicht vor Zugriff auf andere Geräte-Schnittstellen, reflashing oder physischem Zugriff.
- Bei aktivem Schutz schließen Navigationswechsel und Ruhezustand die Admin-Sitzung; fünf falsche PIN-Versuche lassen die Eingabe 30 Sekunden warten. Bei deaktiviertem Schutz öffnet der Admin ohne PIN.
- OpenStreetMap-URL voreingetragen: https://tile.openstreetmap.org/{z}/{x}/{y}.png. Bei erkannter SD-Karte erstellt die Firmware den separaten Kartenstil PHANTOM-OSM mit .url-Datei. Ein vorhandener anderer Kartenstil und dessen eigene Provider-URL werden nicht überschrieben; falls nötig PHANTOM-OSM im Admin auswählen. Bei einer leeren SD-Karte wird der neue Stil automatisch genutzt. Alter einzelner /map-Ordner wird nicht umgebaut.
- Online-Karte: WLAN, SD-Karte als dauerhafter Cache und NUR OFFLINE: AUS erforderlich. Die OSM-Kacheln werden bei Ansicht der Karte angefragt und lokal gespeichert, mit sichtbarer Attribution und PHANTOM-MESH-User-Agent. Kein Offline-Massendownload vom öffentlichen OSM-Server. OSM-Server sind best effort, nicht für Notfalldienst garantiert (https://operations.osmfoundation.org/policies/tiles/).
- Offline-Karten: ADMIN → GPS / KARTE. Separate Raster-PMTiles (PNG) oder einzelne PNG-Kacheln vorher auf SD installieren, z. B. /maps/Herrmann/Herrmann.pmtiles oder /maps/Herrmann/z/x/y.png. NUR OFFLINE: AN unterbindet neue Online-Kachelanfragen. Keine geografischen Kartenarchive mitgeliefert.
- Alarm und zwei Zusatztasten: ADMIN → FAMILIE / SOS. Der Funkkanalindex bleibt 1 (zweiter angezeigter Kanal); Kanalname variabel, Nachrichten erst nach ausdrücklicher Bestätigung. Funkregion, Schlüssel, Gerätenamen bleiben unverändert.

## Beibehalten aus 2.8.6
- Die dekorative Startanzeige läuft jetzt durchgehend, solange der Startbildschirm aktiv ist. Beim Verlassen pausiert sie und läuft bei erneutem Öffnen wieder an; sie verlängert den Bootvorgang nicht.
- Eigenes Branding **HERRMANN | FAMILIENNETZ** auf Home und **HERRMANN | SOS**. Der Kanalname selbst bleibt weiterhin frei konfigurierbar.
- Neue Schaltfläche **ALARM AUSLÖSEN**; die Nachricht beginnt mit `[ALARM]` und enthält den individuell unter SETUP → ADMIN → FAMILIE / SOS → ALARM / TEXT festgelegten Text. Es gibt bewusst keinen voreingestellten Alarmtext. Ohne Text bleibt die Taste deaktiviert.
- Zwei unabhängige Zusatzschaltflächen. Unter SETUP → ADMIN → FAMILIE / SOS jeweils NAME (max. 15 UTF-8-Bytes) und TEXT (max. 120 UTF-8-Bytes) angeben und jedes Feld speichern. Erst dann ist die Taste aktiv. Leeren eines Felds deaktiviert sie wieder. Für sehr lange Namen erscheint ggf. ein Auslassungszeichen.
- Speichern erfolgt lokal in ESP32 NVS (Namespace phantom-family); keine SD-Karte, Internetverbindung oder Cloud nötig. Die Einstellungen sind gerätebezogen, nicht automatisch mit anderen Geräten synchronisiert. Die MUI-/Meshtastic-Backup- und Reset-Funktionen verwalten diese Zusatzdaten nicht separat; sie können bei einer vollständigen Flash-Löschung verloren gehen.
- Alarm, Zusatztexte und SOS-Status werden erst nach ausdrücklicher SENDEN-Bestätigung als normale Meshtastic-Textnachricht auf Kanal 2 gesendet. Der Empfänger verwendet die vorhandenen Benachrichtigungseinstellungen; in 2.8.x noch kein eigenständiger Sirenen- oder Quittierungsmodus; ab 2.9.0 siehe neue Alarmansicht und Lesebestätigungen oben. Optionaler GPS-Zusatz wie zuvor, nur bei privatem Schlüssel.
- Für späteren Dorfbetrieb: getrennte Kanäle für privaten Familienkontakt und freiwillige Nachbarschaftshilfe erwägen. An dieser Version werden keine Kanäle oder Schlüssel automatisch geändert.

## Beibehalten aus 2.8.5
- Neon #2cff05, Schwarz, Weiß, neues Home-Dashboard; die technischen Originalfunktionen sind nun über den Admin-Bereich erreichbar.
- SOS-Reiter: Alles OK, Hilfe, Notfall, optionale letzte Position (auch an Status anhängbar), Chat, Vorschau/Bestätigen/Abbrechen. Nur Meshtastic-Kanalindex 1 (zweiter angezeigter Kanal); der aktuelle Name ist frei änderbar. Keine automatische Einrichtung von Kanal, Schlüssel, Funkregion oder Benutzername. GPS-Position wird nicht über den SOS-Reiter geteilt, wenn nur ein bekannter Standard-/kein Schlüssel vorhanden ist. Die Position kann veraltet sein. Empfang/Weiterleitung sind nicht garantiert; kein Ersatz für den offiziellen Notruf 112.
- Korrekturen: GPS-Toggle/versehentliche Zuweisung im GPS-Shortcut, WLAN-Status und Wiederaktivierung mit unveränderten Zugangsdaten, Karte ohne oder nur mit gleichliegenden Standorten, Karten-URL-Pfadparser, Karten-Neuzeichnung bei WLAN-Reconnect, Speichern des ausgewählten Kartenstils. Keine Kartenkacheln eingebettet. Ab 2.8.8 ist OpenStreetMap als optionale Kartenquelle vorbereitet. Online-Karte benötigt WLAN und eine gültige Kartenquelle; Offline-Karte benötigt passende SD-Kartendaten. Bei Bedarf im Admin-Bereich GPS / KARTE → KARTENSTIL / GPS / URL öffnen, Provider-URL explizit eingeben/speichern. Das T-Deck Plus besitzt GPS, das normale T-Deck nicht zwingend. GPS im Admin-Bereich einschalten und im Freien warten; die Firmware kann ein fehlendes GPS-Modul nicht ersetzen.

## Build
Voraussetzungen: Git, Python 3, PlatformIO und Internetzugang zu den Upstream-Quellen. Im entpackten Verzeichnis `python setup.py` ausführen; `python setup.py --build` baut `t-deck-tft`. Das Skript lädt die exakten Upstream-Commits, wendet den vollständigen GPL-Patch an und flasht nichts. Wenn der Rechner Windows verwendet, kann die Berechtigung für symbolische Links erforderlich sein. Reproduzierbare Basis: Firmware 518d1da5acdee1ac7d61f186f7c8f7dc87c5210a; Device-UI 71ec6f544dfe6a396304401f98744977e7c5a72d. Keine generierten EEZ-Dateien werden handgeändert.

## Update und Test
Die separat gelieferte App-BIN ist für den offiziellen Meshtastic Web Flasher als benutzerdefiniertes Update gedacht (T-Deck, MUI, kein Full Erase). Dieses Quellcode-ZIP ist keine Flash-Datei. Gerätekonfiguration und Schlüssel vor dem Update sichern. Die 16MB-Partitionierung ist unverändert. 

Die Screenshots sind echte LVGL-Host-Renders mit Beispieldaten, keine Fotos vom Gerät. Der erweiterte SOS-Reiter muss vor Einsatz auf zwei echten, passend konfigurierten Geräten mit harmlosen Testnachrichten geprüft werden. GPS, WLAN, Karte, Touch, Trackball, BLE, Leistungsverbrauch, Empfang von Alarmen, Nachrichten und tatsächliche Zustellung sind ohne Hardware nicht abschließend verifiziert. 

Tests: `tests/test_family.cpp` prüft leere Standardwerte, Belegung, Grenzen, Deaktivierung und Validierung des persistenten Records. `tests/test_preferences.cpp` simuliert die ESP32-Preferences-API in RAM für Speichern/Laden, persistentem PIN-Schalter, Migration v1/v2→v3, dauerhafte Betriebsart und Favoriten, getrennte Namespaces und Fehlerfälle (kein physischer NVS-Test). `tests/test_boot.cpp` prüft das eingebettete Logo, fortlaufende Animation über mehrere Zyklen, Anhalten beim Bildschirmwechsel und den SD-Bootlogo-Override; `tests/render_dashboard.cpp` ist der Host-Render-/Smoke-Test für Original-Controls, sechs Familien-Menübuttons als untere Leiste, vier Home-Karten und Admin-Umschalter, genau ein Klickereignis, neun thematische Admin-Untermenüs, kein öffentlicher Bluetooth-Zugang; Netzwerk-Bluetooth im Admin-Modus, PIN-Anzeige/Beenden-Layout, eindeutige Zuordnung der Einstellungszeilen und Admin-Sichtbarkeit, versteckte Bestätigung vor Auswahl, ausgeblendete Hardware-Karten. `tests/test_tile_provider.cpp` ist ein Standalone-Regressionstest für URL-/Koordinatenauflösung, OSM-Voreinstellung und Offline-Sperre ohne Netzverkehr. Dazu prüfen test_blackout.cpp die getrennte Testalarm-Quittierung und Priorität sowie test_modes_nodes_chat.cpp (optional nach PlatformIO-Build) Favoritenreihenfolge, Filter und Lesebestätigungen. LVGL v9.6.0; C++20. Der Host-Test ist unter Linux ausgelegt.

```sh
cmake -S tests -B build-ui-test -DLVGL_DIR=/pfad/zu/lvgl -DUI_DIR=checkout/device-ui
cmake --build build-ui-test -j4
ctest --test-dir build-ui-test --output-on-failure
```

Karten-Anleitung: https://meshtastic.org/docs/configuration/device-uis/meshtasticui/#map . Eine selbst gewählte Online-Quelle kann im Kartenmenü eingegeben werden; bei öffentlichen Servern Nutzungs- und Cachebedingungen beachten, kein Massendownload. Für einen Notfall ist eine vorher getestete Offline-Karte sinnvoll. 

## Lizenz
GPLv3 oder später. Originale Quellen, Autoren und Lizenzhinweise bleiben erhalten. PHANTOM MESH ist keine offizielle Meshtastic-Version. Die mitgelieferten Patchdateien bilden sämtliche Änderungen an den beiden genannten Upstream-Commits ab. Die SD-Datei /boot/logo.png ist optional; ein vorhandenes eigenes SD-Logo kann das eingebaute Logo überlagern.
