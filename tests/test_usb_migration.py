from pathlib import Path
import sys,binascii,struct
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from usb_migration import active_slot
def ota(*records):
    b=bytearray(b"\xff"*8192)
    for i,(seq,state) in enumerate(records):
        struct.pack_into("<I",b,4096*i,seq)
        struct.pack_into("<II",b,4096*i+24,state,binascii.crc32(struct.pack("<I",seq),0xffffffff))
    return bytes(b)
assert active_slot(ota())==0
assert active_slot(ota((1,2)))==0
assert active_slot(ota((1,2),(2,2)))==1
assert active_slot(ota((3,2),(2,2)))==0
assert active_slot(ota((1,2),(2,4)))==0
for data in [ota((1,2),(2,1)),ota((1,0)),ota((1,4)),b"\0"*8192]:
    try:active_slot(data)
    except ValueError:pass
    else:raise AssertionError("ambiguous or pending slot accepted")
print("PASS: known confirmed slots, blank OTA data, aborted slot fallback and pending/ambiguous refusal.")
