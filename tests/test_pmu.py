"""Check the real app's embedded public key; sign and corrupt synthetic ESP images with disposable keys."""
import base64, hashlib, struct, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from ci_release import *
from cryptography.exceptions import InvalidSignature

def reject(fn):
    try: fn()
    except (ValueError,InvalidSignature): return
    raise AssertionError("Ungültige Eingabe akzeptiert")

def synthetic(public,version):
    data=b"PHANTOM MESH "+version.encode()+b"\x00PHANTOM-MESH-OTA-1\n"+public+b"\x00"+bytes(1024)
    head=bytearray(24);head[0]=0xe9;head[1]=1;head[12]=9;head[23]=1
    image=bytes(head)+struct.pack("<II",0x3c000000,len(data))+data
    checksum=0xef
    for b in data:checksum^=b
    image+=bytes((15-len(image)%16))+bytes([checksum])
    return image+hashlib.sha256(image).digest()

def secret_for(key,ser):
    return base64.b64encode(key.private_bytes(ser.Encoding.PEM,ser.PrivateFormat.PKCS8,ser.NoEncryption())).decode()

def main():
    binary,public_path,version=sys.argv[1:]
    actual=Path(binary).read_bytes(); public=public_bytes(public_path)
    assert public+b"\0" in actual
    check_image(actual,version)
    h,s,e=crypto()
    k=e.generate_private_key(e.SECP256R1())
    pub=k.public_key().public_bytes(s.Encoding.PEM,s.PublicFormat.SubjectPublicKeyInfo)
    sim=synthetic(pub,version)
    secret=secret_for(k,s)
    result=sign_image(sim,version,pub,secret)
    assert set(result)==set(ASSETS)
    m,sig,b=verify_package(result[PMU],version,pub)
    assert (m,sig,b)==(result["phantom.manifest"],result["phantom.sig"],result[ASSET])
    pkg=result[PMU]
    for index in (0,4,6,9,8+len(m),len(pkg)-1):
        changed=bytearray(pkg); changed[index]^=1
        reject(lambda:verify_package(changed,version,pub))
    reject(lambda:verify_package(pkg[:-1],version,pub))
    reject(lambda:verify_package(pkg+b"\0",version,pub))
    reject(lambda:verify_package(pkg,version,public))
    reject(lambda:sign_image(sim,version,pub,secret_for(e.generate_private_key(e.SECP256R1()),s)))
    reject(lambda:sign_image(actual,version,pub,secret))
    reject(lambda:sign_image(actual,version,public,"not a secret"))
    print("PASS: Real firmware contains chosen public key; synthetic PMU ECDSA/legacy equivalence, wrong key, malformed header, truncated/extra/tampered bytes, secret mismatch rejected.")
if __name__=="__main__":main()
