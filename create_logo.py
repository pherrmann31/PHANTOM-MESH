#!/usr/bin/env python3
"""Generate the original PHANTOM MESH 284×112 boot artwork and RGB565 header."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)
FONT = Path(sys.argv[2]) if len(sys.argv)>2 else Path('/usr/share/fonts/truetype/dejavu')
S = 3
W,H = 284,112
im=Image.new('RGB',(W*S,H*S),'black'); d=ImageDraw.Draw(im)
neon='#2cff05'; white='#ffffff'; muted='#103b0b'; faint='#102010'
def line(points,color,width=1):
    d.line([(round(x*S),round(y*S)) for x,y in points],fill=color,width=width*S,joint='curve')
def dot(x,y,r,fill):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=fill)
def center(txt,y,sz,font,color):
    f=ImageFont.truetype(str(FONT/font),sz*S)
    d.text((W*S/2,y*S),txt,font=f,fill=color,anchor='mt')
# Thin framing and understated PCB motif.
for a,b,c in [( (3,19),(3,3),(20,3)),((264,3),(280,3),(280,19)),((3,93),(3,108),(20,108)),((264,108),(280,108),(280,93))]:
    line([a,b,c],neon,2)
for i in range(4):
    yy=14+i*10
    line([(14,yy),(70-i*6,yy),(84-i*5,yy+12)],faint)
    line([(270,yy),(214+i*6,yy),(200+i*5,yy+12)],faint)
    dot(14,yy,1,muted);dot(270,yy,1,muted)
# PH monogram as angular conductive paths. H shares no stroke with the P.
line([(104,61),(104,10),(131,10),(143,22),(143,30),(132,41),(114,41)],neon,4)
line([(154,10),(154,61)],neon,4)
line([(179,10),(179,61)],neon,4)
line([(154,35),(179,35)],neon,4)
for x,y in [(104,61),(114,41),(154,10),(179,61)]: dot(x,y,3,neon)
# Radio pulses, deliberately isolated from the lettering.
for points in [[(85,26),(81,31),(81,40),(85,45)],[(78,20),(72,28),(72,43),(78,51)],[(198,26),(202,31),(202,40),(198,45)],[(205,20),(211,28),(211,43),(205,51)]]:
    line(points,muted,2)
f=ImageFont.truetype(str(FONT/'DejaVuSansCondensed-BoldOblique.ttf'),25*S)
wordmark='PHANTOM MESH'; start=(W*S-d.textlength(wordmark,font=f))/2
d.text((start,69*S),'PHANTOM',font=f,fill=white,anchor='lt')
d.text((start+d.textlength('PHANTOM ',font=f),69*S),'MESH',font=f,fill=neon,anchor='lt')
center('NO INTERNET. NO LIMITS.',91,8,'DejaVuSansMono-Bold.ttf',white)
# Original image leaves space for the non-blocking activity scan.
line([(42,104),(242,104)],muted,3)
im = im.resize((W,H),Image.Resampling.LANCZOS)
im.save(OUT/'phantom-logo.png')
# LVGL true-color image data (little-endian RGB565).
bs=[]
for r,g,b in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
    p=((r>>3)<<11)|((g>>2)<<5)|(b>>3)
    bs.extend((p&255,p>>8))
with (OUT/'PhantomLogoPixels.inc').open('w',encoding='utf-8') as f:
    for i in range(0,len(bs),24):
        f.write('    '+', '.join(f'0x{x:02x}' for x in bs[i:i+24])+',\n')
# Approximate 320×240 preview with the same coordinates as the firmware; LVGL uses Montserrat fonts.
preview=Image.new('RGB',(320,240),'black');preview.paste(im,(18,40));p=ImageDraw.Draw(preview)
for t,y,size,color in [('PHILIPP HERRMANN EDITION',183,14,neon),('2.8.4.518d1da',215,14,white)]:
    p.text((160,y),t,font=ImageFont.truetype(str(FONT/'DejaVuSans.ttf'),size),anchor='mm',fill=color)
p.rectangle((88,143,141,146),fill=neon)
preview.save(OUT/'startbildschirm-vorschau.png')
