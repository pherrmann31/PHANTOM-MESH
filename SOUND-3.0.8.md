# PHANTOM MESH 3.0.8 – Sound Update
## Admin → Töne
Globale Lautstärke (20–100 %), normale Töne stumm, lokaler Stopp und Notfall
trotz stumm bleiben erhalten. Sieben Ereignisse: Nachricht, Alles OK, Hilfe,
SOS/Notfall, Familienalarm, Testalarm, Firmware-Update. Ereignis antippen;
mit TON bzw. VORHERIGER TON zwischen 20 Signaltönen, 10 SD-Plätzen und AUS wählen.
TONPEGEL: global oder 20–100 % der globalen Lautstärke. HÖRPROBE spielt lokal;
kein Funkalarm und kein Mesh-Paket. Standardton setzt nur dieses Ereignis zurück.
Standardeinstellungen im Hauptmenü durch zweimaliges Tippen bestätigen.
Speicherung unmittelbar in NVS; Altprofil wird beim ersten Start übernommen,
einschließlich der vorherigen Variante, Stummschaltung und Notfalloption.
Das bisherige NVS-Format bleibt erhalten, sodass eine alte Firmware ihre alten
Einstellungen lesen kann; neue Zuordnungen sind dort nicht verfügbar.
Zurück bleibt außerhalb des scrollbaren Inhalts. Im Benutzermodus bleiben nur
die bisherigen einfachen Einstellungen zugänglich.

## SD
Eigene Signale oder selbst aufgenommene Sprachansagen in /phantom-sounds/01.wav
bis /phantom-sounds/10.wav speichern. Format: PCM WAV, 16 Bit, mono, 16 kHz,
maximal 5 Sekunden, Standardheader ohne weitere Chunks. Die SD-Karte wird nicht
neu initialisiert; verwendet wird der bereits vom Gerät genutzte IStorage-Pfad.
Bei fehlender Karte, ungültiger Datei, zu wenig PSRAM, gesperrtem OTA-Zugriff
oder Decoder-Startfehler wird der bisherige Standardton des Ereignisses genutzt.
WAV wird begrenzt in PSRAM geladen, dann auf dem vorhandenen Audioausgang abgespielt.
Keine zusätzliche I2S-Instanz; keine Änderung von Funkprotokoll, Frequenz oder Kanal.
Realer SOS/Alarm hat Vorrang vor Hörprobe; Wiederholung wie bisher bis zur
12-Sekunden-Grenze (laufender Ton endet regulär). Lokaler Stopp bleibt verfügbar.
Das Abschalten eines einzelnen Ereignisses gilt wie bisher auch für Alarm/SOS.

## Prüfung auf einem Testgerät
1. GitHub Actions muss vollständig grün sein. Erst dann Testgerät aktualisieren.
2. Bestehende Einstellungen nach dem Start vergleichen. Alle 20 Signale hören.
3. Kurze eigene WAV/Sprachansage einspielen; Lautstärke, Neustart und Zuordnung prüfen.
4. SD-Datei entfernen/ungültige Datei auswählen → Standardton. SD-Auswurf,
   SD-Rescan, Kartennutzung und FTP gleichzeitig bzw. nacheinander prüfen.
5. Nachricht, Hilfe, Testalarm, Familienalarm und SOS im eigenen Testnetz
   prüfen. Hörprobe darf realen Alarm nicht überlagern. Lokalen Stopp testen.
6. Audioqualität/Latenz, Trackball, Lautsprecher, WLAN, OTA und Stromverbrauch
   auf T-Deck sowie T-Deck Plus überprüfen. Erst danach Update bestätigen.
Keine realen Notfallnachrichten für Tests verwenden.
