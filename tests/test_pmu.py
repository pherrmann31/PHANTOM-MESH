import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from ci_release import assemble,verify_package
def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError("Ungültige Eingabe akzeptiert")
data=Path(sys.argv[1]).read_bytes();v=sys.argv[2]
pkg=assemble(data,v);assert verify_package(pkg,v)==data
for index in (0,4,6,9,len(pkg)-1):
    changed=bytearray(pkg);changed[index]^=1
    reject(lambda:verify_package(changed,v))
reject(lambda:verify_package(pkg[:-1],v));reject(lambda:verify_package(pkg+b"\0",v))
reject(lambda:verify_package(pkg,"0.0.0"))
print("PASS: PMU2 checksum and image exact, malformed header, modified data, wrong version, truncation and extra bytes rejected.")
