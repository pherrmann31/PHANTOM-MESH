"""Sign one tested firmware image with the GitHub Actions secret; verify the embedded key.
No key is written to disk or printed. Retain the old three assets for migration.
"""
from pathlib import Path
import argparse, base64, os, struct
from release import check_image, manifest, crypto, ASSET, require
from release_config import public_bytes
PMU="PHANTOM-MESH-UPDATE.pmu"
ASSETS=(PMU,ASSET,"phantom.manifest","phantom.sig")

def assemble(data, raw, sig):
    require(0<len(raw)<=400 and 0<len(sig)<=128,"PMU-Kopf ungültig")
    return struct.pack("<4sHH",b"PMU1",len(raw),len(sig))+raw+sig+data

def unpack(data):
    require(len(data)>=8,"PMU zu kurz")
    magic,m,s=struct.unpack_from("<4sHH",data)
    require(magic==b"PMU1" and 0<m<=400 and 0<s<=128 and len(data)>8+m+s,"PMU-Kopf ungültig")
    return data[8:8+m],data[8+m:8+m+s],data[8+m+s:]

def verify_package(package,version,public):
    hashes,ser,ec=crypto()
    raw,sig,data=unpack(package)
    require(raw==manifest(data,version,"stable"),"PMU-Manifest/Hash falsch")
    key=ser.load_pem_public_key(public)
    key.verify(sig,raw,ec.ECDSA(hashes.SHA256()))
    return raw,sig,data

def sign_image(data, version, public, secret):
    hashes,ser,ec=crypto()
    check_image(data,version)
    require(public+b"\0" in data,"Öffentlicher Schlüssel ist nicht im Firmware-Image enthalten")
    try:
        private=ser.load_pem_private_key(base64.b64decode(secret,validate=True),password=None)
    except Exception:
        raise ValueError("Actions Secret fehlt oder ist ungültig") from None
    require(isinstance(private,ec.EllipticCurvePrivateKey) and isinstance(private.curve,ec.SECP256R1),"P-256-Schlüssel erforderlich")
    require(private.public_key().public_bytes(ser.Encoding.PEM,ser.PublicFormat.SubjectPublicKeyInfo)==public,"Secret passt nicht zum eingebauten öffentlichen Schlüssel")
    raw=manifest(data,version,"stable")
    sig=private.sign(raw,ec.ECDSA(hashes.SHA256()))
    package=assemble(data,raw,sig)
    assert verify_package(package,version,public)==(raw,sig,data)
    return {PMU:package,ASSET:data,"phantom.manifest":raw,"phantom.sig":sig}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--bin",type=Path,required=True);p.add_argument("--version",required=True)
    p.add_argument("--public",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    secret=os.environ.pop("PHANTOM_SIGNING_KEY_B64","")
    require(bool(secret),"GitHub Actions Secret PHANTOM_SIGNING_KEY_B64 fehlt")
    result=sign_image(a.bin.read_bytes(),a.version,public_bytes(a.public),secret)
    a.out.mkdir(parents=True,exist_ok=False)
    for name,data in result.items():
        (a.out/name).write_bytes(data)
    print("PMU und kompatible Altdateien erfolgreich signiert und geprüft.")
if __name__=="__main__":
    main()
