"""Generate the build-time public trust anchor and version. Never accepts private keys."""
from pathlib import Path
import argparse, re
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

def public_bytes(path):
    key=serialization.load_pem_public_key(Path(path).read_bytes())
    if not isinstance(key,ec.EllipticCurvePublicKey) or not isinstance(key.curve,ec.SECP256R1):
        raise ValueError("P-256 public.pem erforderlich")
    return key.public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)

def generate(public,version,target):
    if not re.fullmatch(r"(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})",version):
        raise ValueError("VERSION ungültig")
    pem=public_bytes(public)
    escaped=pem.decode('ascii').replace('\n','\\n')
    Path(target).write_text('#pragma once\n#define PHANTOM_RELEASE_VERSION "'+version+'"\n#define PHANTOM_RELEASE_PUBLIC_KEY "'+escaped+'"\n',encoding='ascii')
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument('public');p.add_argument('version');p.add_argument('target')
    a=p.parse_args();generate(a.public,a.version,a.target)
