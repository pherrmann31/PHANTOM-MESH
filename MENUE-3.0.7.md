# PHANTOM MESH 3.0.7 – Menü-Neuordnung

## Setup (genau fünf sichtbare Hauptpunkte)
1. MODUS – Admin öffnen, ggf. PIN.
2. ANZEIGE – Helligkeit, Abschaltzeit, Farbschema, Sprache.
3. TÖNE – direkt zu Lautstärke, normalen Tönen An/Aus, lokalem Alarm-Stopp und Nachrichten-Banner.
4. FIRMWARE-UPDATE – Online-Prüfung, Installation und Bestätigung/Teststart.
5. GERÄTEINFO – bisherige Geräteinformationen inkl. PHANTOM-Version.

Kein Neustart/Ausschalten im Benutzer-Modus. Der native Handler ist Admin-geschützt.

## Admin (Reihenfolge)
1. MODUS – Benutzer-Modus.
2. GERÄT & ANZEIGE – Benutzername, Kontakt-QR, Helligkeit, Abschaltzeit, Farbschema, Sprache, Eingabesteuerung, Kalibrierung.
3. TÖNE – direkt zur Tonsteuerung: Lautstärke, normale Töne, lokaler Stopp, Notfall trotz Stumm, Nachricht, Alles OK, Hilfe, SOS/Notfall, Familienalarm, Testalarm, Update; je Ereignis Standard/Alternative/Aus und Hörprobe. Kein Banner im Admin-Tonmenü.
4. FUNK & KANÄLE – Region, Preset, Gerätemodus, Funk senden, Kanalverwaltung inklusive Familienkanal.
5. NETZWERK – WLAN (Unterseite für Schalter und Zugangsdaten), Bluetooth, MQTT, FTP.
6. GPS & KARTE – GPS, Nur Offline, Kartenstil/GPS/URL und Kartenstatus (native Kartenoptionen bleiben erhalten).
7. FAMILIE & SOS – Familienkanal als reine Statusanzeige, Alarmtext, Zusatztasten 1/2 (Name/Text in benachbarten Zeilen), Treffpunkte 1–3, Familienprofil speichern/laden.
8. NACHRICHTEN – Banner, Kanalchats, Chats & Nachrichtendetails.
9. KNOTEN & FAVORITEN – Knotenliste, Filter/Hervorhebung, Favorit setzen/entfernen.
10. SICHERHEIT – Admin-PIN, PIN ändern, Bildschirmsperre.
11. SYSTEM & SD – Firmware-Update mit SD und Diagnose, Geräteinfo, Backup/Restore, SD neu einlesen, kontextabhängige SD-Wartung (Auswerfen/Formatierung durch Langdruck), Neustart/Ausschalten, Reset.
12. DIAGNOSE – technischer Status, RAM, Mesh-Detektor, Signalstärke, Funkroute, Nachbarn, Statistik, Paketprotokoll.

## Design und Zuständigkeit
- Bestehendes Neon-Grün #2CFF05, Schwarz/Weiß, deutsches Branding und Navigation bleiben. Eigene Menüzeilen erhalten einheitliche Höhen und umbruchfähige Titel.
- ZURÜCK oben und beim Scrollen fest: eigene Einstellungslisten, Familienliste/-Editor, GPS/Karte-Einstiegsseite, PIN und Geräteinfo; in Ton- und Update-Dialogen sitzt der Rückweg außerhalb der scrollbaren Inhaltsfläche. Rollback ist eine gesonderte bestätigungspflichtige Aktion, nicht allgemeine Navigation.
- Die nativen Meshtastic-Unterdialoge (z.B. einzelne Auswahlfenster, Karten-OSD, Backup/Reset) bleiben mit ihren bestehenden Eingabe-/Speicher-/Abbrechen-Mechanismen erhalten. Ihre internen Layouts wurden ohne vollständig ausgecheckten Upstream und LVGL nicht neu angeordnet. Sichtprüfung auf dem realen Gerät erforderlich.
- Ein Bearbeitungsort für Kanal 2 (Funk & Kanäle); die bisherige zweite Bearbeitungsschaltfläche in Familie & SOS ersetzt eine Statuszeile. SD-Einlesen nur in System & SD; Kartenstatus bleibt sichtbar.
- Benutzer und Admin haben bewusst Zugriff auf die jeweils zugelassenen gemeinsamen Funktionen. Innerhalb des Admin-Menüs gibt es keine zweite Bearbeitungsseite für dieselben neuen Zuordnungen. Die Einstellungsregression prüft, dass alte, nicht zugeordnete Einträge nicht wieder sichtbar werden.
- Die intern festgelegten Funk-/SOS-/OTA-/NVS-Datenmodelle und die gepinnte Hardware-/Upstream-Basis bleiben erhalten.

Die neue Struktur wurde als Quellstand vorbereitet. Kein vollständiger ESP32- oder LVGL-Build in dieser Umgebung; Actions muss erfolgreich sein, bevor Firmware freigegeben wird.
