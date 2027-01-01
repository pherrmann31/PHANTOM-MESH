#!/usr/bin/env python3
"""Convert a user-owned PCM WAV (16 bit, mono/stereo, maximum five seconds) to PHANTOM WAV."""
import argparse, struct, wave
from pathlib import Path
def convert(src, dst):
    if src.resolve()==dst.resolve():raise ValueError("Quelle und Ziel müssen unterschiedlich sein.")
    with wave.open(str(src),'rb') as f:
        rate=f.getframerate(); nch=f.getnchannels(); frames=f.getnframes()
        if f.getsampwidth()!=2 or nch not in (1,2) or not 8000<=rate<=96000 or not 1<=frames<=5*rate:
            raise ValueError("PCM WAV, 16 Bit, mono/stereo, 8–96 kHz, maximal 5 Sekunden.")
        raw=f.readframes(frames)
        if len(raw)!=frames*nch*2:raise ValueError("Datei ist unvollständig.")
    samples=list(struct.unpack('<'+'h'*(frames*nch),raw))
    mono=samples if nch==1 else [(samples[i]+samples[i+1])//2 for i in range(0,len(samples),2)]
    n=min(80000,max(1,round(frames*16000/rate)))
    result=[]
    for i in range(n):
        pos=i*rate/16000;a=min(int(pos),len(mono)-1);b=min(a+1,len(mono)-1)
        result.append(round(mono[a]+(mono[b]-mono[a])*(pos-int(pos))))
    dst.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(dst),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(16000)
        out.writeframes(struct.pack('<'+'h'*len(result),*result))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('destination',type=Path);a=p.parse_args()
    try:convert(a.source,a.destination)
    except (ValueError,OSError,wave.Error) as e: p.exit(1,f"Fehler: {e}\n")
    print(f"PHANTOM WAV erstellt: {a.destination}")
if __name__=='__main__':main()
