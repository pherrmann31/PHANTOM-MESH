#!/usr/bin/env python3
"""Build output checks and offline release signing. Never flashes or uploads."""
import argparse, getpass, hashlib, json, os, re, shutil, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ASSET = "PHANTOM-MESH-TDeck-OTA.bin"
SLOT = 0x640000

def require(cond, msg):
    if not cond: raise ValueError(msg)

def check_image(data, version=None):
    require(24 < len(data) <= SLOT and data[0] == 0xe9 and data[12:14] == b'\x09\x00', "Kein passendes ESP32-S3-Image")
    require(1 <= data[1] <= 16 and data[23] == 1, "Image-Header ungültig")
    p, checksum = 24, 0xef
    for _ in range(data[1]):
        require(p+8 <= len(data), "Segment-Header fehlt")
        _, n = struct.unpack_from("<II", data, p); p += 8
        require(p+n <= len(data), "Segment abgeschnitten")
        for b in data[p:p+n]: checksum ^= b
        p += n
    end = (p+16)//16*16
    require(end+32 == len(data) and data[end-1] == checksum, "Image-Prüfsumme/Länge falsch")
    require(hashlib.sha256(data[:end]).digest() == data[end:], "ESP-Image-Hash falsch")
    if version:
        require(("PHANTOM MESH "+version+"\0").encode() in data and b'PHANTOM-MESH-OTA-1\n' in data, "PHANTOM-Version/OTA-Marker fehlt")
    return hashlib.sha256(data).hexdigest()

def check_partitions(data):
    entries = {}; p = 0
    while data[p:p+2] == b'\xaa\x50':
        _, t, sub, off, size, name, flags = struct.unpack_from("<HBBII16sI", data, p)
        entries[name.split(b'\0')[0].decode()] = (t,sub,off,size,flags); p += 32
    require(data[p:p+2] == b'\xeb\xeb' and hashlib.md5(data[:p]).digest() == data[p+16:p+32], "Partitions-MD5 falsch")
    expected = {"nvs":(1,2,0x9000,0x5000,0), "otadata":(1,0,0xe000,0x2000,0), "app0":(0,16,0x10000,SLOT,0), "app1":(0,17,0x650000,SLOT,0), "spiffs":(1,130,0xc90000,0x360000,0), "coredump":(1,3,0xff0000,0x10000,0)}
    require(entries == expected, "Partitionslayout weicht ab")
    return entries

def manifest(data, version, channel):
    require(re.fullmatch(r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})", version), "Versionsformat ungültig")
    require(channel in ("stable","beta"), "Kanal ungültig")
    digest = check_image(data, version)
    return f"PHANTOM-MESH-OTA-1\nversion={version}\nchannel={channel}\ntarget=t-deck-tft\nsize={len(data)}\nsha256={digest}\n".encode()

def crypto():
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    return hashes, serialization, ec

def keygen(dest):
    _, ser, ec = crypto()
    dest.mkdir(parents=True, exist_ok=True)
    require(not (dest/"private.pem").exists() and not (dest/"public.pem").exists(), "Schlüssel existiert bereits")
    pw = getpass.getpass("Neues Schlüsselpasswort (mind. 12 Zeichen): ")
    require(len(pw) >= 12 and pw == getpass.getpass("Wiederholen: "), "Passwort ungültig")
    key = ec.generate_private_key(ec.SECP256R1())
    fd = os.open(dest/"private.pem", os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600)
    with os.fdopen(fd,"wb") as f: f.write(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.BestAvailableEncryption(pw.encode())))
    (dest/"public.pem").write_bytes(key.public_key().public_bytes(ser.Encoding.PEM,ser.PublicFormat.SubjectPublicKeyInfo))
    print("Privater Schlüssel bleibt offline; nur public.pem auf SD kopieren.")

def sign(args):
    hashes, ser, ec = crypto()
    data = args.bin.read_bytes(); man = manifest(data,args.version,args.channel)
    key = ser.load_pem_private_key(args.key.read_bytes(),password=getpass.getpass("Privates Schlüsselpasswort: ").encode())
    require(isinstance(key,ec.EllipticCurvePrivateKey) and isinstance(key.curve,ec.SECP256R1),"P-256-Schlüssel erforderlich")
    sig = key.sign(man,ec.ECDSA(hashes.SHA256()))
    key.public_key().verify(sig,man,ec.ECDSA(hashes.SHA256()))
    args.out.mkdir(parents=True,exist_ok=True)
    for name in (ASSET,"phantom.manifest","phantom.sig"): require(not (args.out/name).exists(),"Zielordner muss leer sein")
    (args.out/ASSET).write_bytes(data); (args.out/"phantom.manifest").write_bytes(man); (args.out/"phantom.sig").write_bytes(sig)
    print("Signiert und geprüft; alle drei Dateien gemeinsam veröffentlichen.")

def verify(args):
    hashes,ser,ec=crypto()
    m= (args.dir/"phantom.manifest").read_bytes()
    sig=(args.dir/"phantom.sig").read_bytes()
    data=(args.dir/ASSET).read_bytes()
    require(m==manifest(data,args.version,args.channel),"Manifest/Datei stimmen nicht überein")
    key=ser.load_pem_public_key(args.key.read_bytes())
    require(isinstance(key,ec.EllipticCurvePublicKey) and isinstance(key.curve,ec.SECP256R1),"P-256-Schlüssel erforderlich")
    key.verify(sig,m,ec.ECDSA(hashes.SHA256()))
    print("Signatur und ESP-Image gültig.")

def collect(args):
    app=list(args.build.glob("firmware-*.bin")); app=[p for p in app if ".factory." not in p.name]
    require(len(app)==1,"Buildordner muss genau eine App-BIN enthalten")
    data=app[0].read_bytes(); digest=check_image(data,args.version)
    parts=(args.build/"partitions.bin").read_bytes(); check_partitions(parts)
    boot=(args.build/"bootloader.bin").read_bytes(); check_image(boot)
    factory=app[0].with_name(app[0].stem+".factory.bin").read_bytes()
    require(factory[:len(boot)]==boot and factory[0x8000:0x8000+len(parts)]==parts and factory[0x10000:]==data,"Factory-Offsets stimmen nicht")
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/f"PHANTOM-MESH-{args.version}-TDeck-USB-update.bin").write_bytes(data)
    (args.out/ASSET).write_bytes(data)
    (args.out/f"PHANTOM-MESH-{args.version}-TDeck-USB-factory.bin").write_bytes(factory)
    (args.out/"SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in sorted(args.out.glob("*.bin"))))
    print(f"ESP-Image, Partitions-MD5, Factory-Offsets: OK. App: {len(data)}/{SLOT}, SHA256 {digest}")

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="cmd",required=True)
    k=sub.add_parser("keygen"); k.add_argument("--out-dir",type=Path,required=True)
    c=sub.add_parser("collect"); c.add_argument("--build",type=Path,required=True); c.add_argument("--out",type=Path,required=True); c.add_argument("--version",required=True)
    for name in ("sign","verify"):
        s=sub.add_parser(name); s.add_argument("--key",type=Path,required=True); s.add_argument("--version",required=True); s.add_argument("--channel",choices=["stable","beta"],required=True)
        if name=="sign": s.add_argument("--bin",type=Path,required=True); s.add_argument("--out",type=Path,required=True)
        else: s.add_argument("--dir",type=Path,required=True)
    a=p.parse_args()
    if a.cmd=="keygen": keygen(a.out_dir)
    elif a.cmd=="collect": collect(a)
    elif a.cmd=="sign": sign(a)
    else: verify(a)
if __name__=="__main__": main()
