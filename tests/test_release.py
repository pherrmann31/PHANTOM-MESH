"""Release protocol tests against actual app + partition image. Test key exists only in RAM."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from release import check_image, check_partitions, manifest, crypto
from cryptography.exceptions import InvalidSignature
def reject(fn):
    try: fn()
    except (ValueError, InvalidSignature): return
    raise AssertionError("Ungültige Eingabe akzeptiert")
def main():
    app=Path(sys.argv[1]).read_bytes()
    parts=Path(sys.argv[2]).read_bytes()
    version=sys.argv[3]
    assert check_image(app,version)
    check_partitions(parts)
    hashes,_,ec=crypto()
    key=ec.generate_private_key(ec.SECP256R1())
    m=manifest(app,version,"stable")
    sig=key.sign(m,ec.ECDSA(hashes.SHA256()))
    public=key.public_key()
    public.verify(sig,m,ec.ECDSA(hashes.SHA256()))
    reject(lambda: public.verify(sig,m.replace(b"stable",b"beta"),ec.ECDSA(hashes.SHA256())))
    reject(lambda: public.verify(sig,m.replace(b"t-deck-tft",b"other"),ec.ECDSA(hashes.SHA256())))
    reject(lambda: ec.generate_private_key(ec.SECP256R1()).public_key().verify(sig,m,ec.ECDSA(hashes.SHA256())))
    reject(lambda: public.verify(sig[:-1]+bytes([sig[-1]^1]),m,ec.ECDSA(hashes.SHA256())))
    bad=bytearray(app);bad[100]^=1
    reject(lambda: check_image(bad,version))
    reject(lambda: check_image(app[:-1],version))
    reject(lambda: check_image(app,"0.0.0"))
    bad=bytearray(parts);bad[20]^=1
    reject(lambda: check_partitions(bad))
    reject(lambda: manifest(app,version,"nightly"))
    reject(lambda: manifest(app,version,"beta"))
    print("PASS: ECDSA P-256/SHA256, falscher Schlüssel, manipulierte Signatur/Kanal/Ziel, beschädigtes/abgeschnittenes Image, falsche Version, manipulierte Partitionstabelle.")
if __name__=="__main__": main()
