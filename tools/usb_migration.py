"""One-time USB migration for a confirmed PHANTOM 16 MB LCD installation.
Reads a complete backup and validates the boot selection; writes only the selected app slot.
No factory erase, no OTA data changes, no automatic recovery after this USB write.
"""
from pathlib import Path
import binascii,datetime,hashlib,struct,subprocess,sys
from release import check_image,check_partitions,SLOT
ROOT=Path(__file__).resolve().parents[1]
def active_slot(ota):
    if len(ota)!=8192:raise ValueError("OTA-Daten unvollständig")
    if ota==b"\xff"*8192:return 0
    records=[]
    for offset in (0,4096):
        seq,state,crc=struct.unpack_from("<I",ota,offset)[0],struct.unpack_from("<II",ota,offset+24)[0],struct.unpack_from("<I",ota,offset+28)[0]
        if seq==0xffffffff or not seq:continue
        if crc!=binascii.crc32(struct.pack("<I",seq),0xffffffff):continue
        if state in (3,4):continue
        records.append((seq,state))
    if not records:raise ValueError("Kein eindeutig gültiger OTA-Slot")
    seq,state=max(records)
    if state not in (2,0xffffffff):raise ValueError("Teststart noch nicht bestätigt oder unbekannter Status. Bitte erst am Gerät bestätigen.")
    return (seq-1)%2
def existing_app(slot_data):
    if len(slot_data)!=SLOT or slot_data[0]!=0xe9:raise ValueError("Bisherige App nicht erkannt.")
    p=24
    for _ in range(slot_data[1]):
        if p+8>len(slot_data):raise ValueError("Alte App beschädigt")
        n=struct.unpack_from("<I",slot_data,p+4)[0];p+=8+n
        if p>len(slot_data):raise ValueError("Alte App beschädigt")
    end=(p+16)//16*16
    data=slot_data[:end+32]
    check_image(data)
    if b"PHANTOM MESH " not in data:raise ValueError("Keine bisherige PHANTOM-Firmware erkannt.")
    return data
def main():
    from serial.tools.list_ports import comports
    version=(ROOT/"VERSION").read_text().strip()
    image=ROOT/f"PHANTOM-MESH-{version}-TDeck-USB-update.bin"
    if not image.exists():image=ROOT/"dist"/"PHANTOM-MESH-TDeck-OTA.bin"
    digest=check_image(image.read_bytes(),version)
    print("Nur T-Deck/T-Deck Plus LCD mit vorhandener PHANTOM-Firmware, 16 MB.")
    print("Gerät geladen, SD bei Bedarf vorher sichern, Browser/Flasher schließen.")
    for p in comports():print(p.device,p.description)
    port=input("COM-Port des T-Deck (z.B. COM5): ").strip()
    if not port:raise SystemExit("Abgebrochen")
    if input("Nur Backup und Prüfung starten? [JA]: ").strip().upper()!="JA":raise SystemExit("Abgebrochen")
    base=Path.home()/"PHANTOM-MESH-USB-Backups"
    backup=base/datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup.mkdir(parents=True,exist_ok=False)
    full=backup/"flash-16MB.bin"
    def esp(*args):subprocess.run([sys.executable,"-m","esptool","--chip","esp32s3","--port",port,"--baud","460800","--after","no-reset",*map(str,args)],check=True)
    esp("read-flash","0x0","0x1000000",full)
    data=full.read_bytes()
    if len(data)!=0x1000000:raise ValueError("Backup nicht vollständig; kein Flash.")
    (backup/"SHA256.txt").write_text(hashlib.sha256(data).hexdigest()+"  flash-16MB.bin\n")
    check_partitions(data[0x8000:0x9000])
    slot=active_slot(data[0xe000:0x10000]);offset=(0x10000,0x650000)[slot]
    old=existing_app(data[offset:offset+SLOT])
    (backup/"previous-app.bin").write_bytes(old)
    (backup/"INFO.txt").write_text(f"Slot app{slot}, FLASH-OFFSET {hex(offset)}\nBackup enthält private Geräte-Konfiguration; nicht teilen.\n")
    print("Backup:",backup)
    print(f"Bestätigter Startslot app{slot}, {hex(offset)}, SHA256 neue App {digest}")
    print("Es wird ausschließlich die bisherige App ersetzt. NVS und SD werden nicht absichtlich verändert.")
    print("Für diesen USB-Wechsel kein automatisches Rollback; das vollständige Backup bleibt erhalten.")
    if input(f"PHANTOM MESH {version} an diesem Slot schreiben? [FLASH]: ").strip().upper()!="FLASH":
        raise SystemExit("Nur Backup erstellt, keine Firmware geschrieben.")
    esp("write-flash",hex(offset),image)
    esp("verify-flash",hex(offset),image)
    print("USB-Image gelesen/geprüft. T-Deck jetzt per Reset oder Aus/Ein neu starten.")
if __name__=="__main__":
    try:main()
    except (ValueError,subprocess.CalledProcessError,OSError) as exc:raise SystemExit(f"Abbruch: {exc}. Backup nicht löschen; bei Schreibfehler nicht blind erneut flashen.")
