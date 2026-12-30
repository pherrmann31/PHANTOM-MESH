"""Create and verify the checksum-only PMU2 package. No signing key or secret."""
from pathlib import Path
import argparse, struct
from release import manifest, require
PMU="PHANTOM-MESH-UPDATE.pmu"
def assemble(data, version):
    raw=manifest(data,version,"stable")
    require(0<len(raw)<=400,"PMU-Kopf ungültig")
    return struct.pack("<4sHH",b"PMU2",len(raw),0)+raw+data
def unpack(package):
    require(len(package)>=8,"PMU zu kurz")
    magic,m,reserved=struct.unpack_from("<4sHH",package)
    require(magic==b"PMU2" and 0<m<=400 and reserved==0 and len(package)>8+m,"PMU2-Kopf ungültig")
    return package[8:8+m],package[8+m:]
def verify_package(package,version):
    raw,data=unpack(package)
    require(raw==manifest(data,version,"stable"),"PMU-Manifest/Hash falsch")
    return data
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bin",type=Path,required=True);p.add_argument("--version",required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    data=a.bin.read_bytes();pmu=assemble(data,a.version)
    assert verify_package(pmu,a.version)==data
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/PMU).write_bytes(pmu)
    print("PMU2: Image, SHA-256, Länge, Version geprüft. Keine Signatur.")
if __name__=="__main__":main()
