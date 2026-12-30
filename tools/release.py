#!/usr/bin/env python3
"""Build output checks and unsigned PMU release packaging. Never flashes or uploads."""
import argparse, hashlib, re, struct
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
        require(("PHANTOM MESH "+version+"\0").encode() in data and b'PHANTOM-MESH-OTA-2\n' in data, "PHANTOM-Version/OTA-Marker fehlt")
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
    require(channel == "stable", "Kanal ungültig")
    digest = check_image(data, version)
    return f"PHANTOM-MESH-OTA-2\nversion={version}\nchannel={channel}\ntarget=t-deck-tft\nsize={len(data)}\nsha256={digest}\n".encode()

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
    c=sub.add_parser("collect"); c.add_argument("--build",type=Path,required=True); c.add_argument("--out",type=Path,required=True); c.add_argument("--version",required=True)
    a=p.parse_args()
    collect(a)
if __name__=="__main__": main()
