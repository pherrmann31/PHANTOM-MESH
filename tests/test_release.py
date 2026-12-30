import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from release import check_image,check_partitions,manifest
def reject(fn):
    try:fn()
    except ValueError:return
    raise AssertionError("Ungültige Eingabe akzeptiert")
data=Path(sys.argv[1]).read_bytes();parts=Path(sys.argv[2]).read_bytes();v=sys.argv[3]
check_image(data,v);check_partitions(parts)
bad=bytearray(data);bad[100]^=1
reject(lambda:check_image(bad,v));reject(lambda:check_image(data[:-1],v));reject(lambda:check_image(data,"0.0.0"))
bad=bytearray(parts);bad[20]^=1;reject(lambda:check_partitions(bad))
reject(lambda:manifest(data,v,"beta"))
print("PASS: ESP32-S3 Image, SHA256, Länge, Ziel/Version und Partitionen; beschädigte Images abgelehnt.")
