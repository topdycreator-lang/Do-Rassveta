"""Artwork for Lev's meter, dry cell and paper strips. Units printed on one sheet."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import sin,cos
base=Path(__file__).resolve().parents[1]/"game/assets"
def font(size,key="OpenSans-CondBold"):
    return ImageFont.truetype(str(base/"ui"/(key+".ttf")),size)
im=Image.new("RGB",(1024,1024),"#655449")
d=ImageDraw.Draw(im)
paper="#eddfbc"; ink="#2b3031"; red="#9c392b"
def label(x,y,w,h,t,sz=59,color=ink,lining=paper,ff="OpenSans-CondBold"):
    d.rectangle((x,y,x+w-1,y+h-1),lining)
    d.text((x+w//2,y+h//2-4),t,color,font(sz,ff),anchor='mm')
d.rectangle((0,0,643,453),paper)
# The pointer rotates about the shaft 41 mm above the lower edge.
cx=322;cy=370
for index in range(41):
    a=(index-20)*.87/20.
    core=index%20==0
    long=core or index%5==0
    def p(r):return cx+sin(a)*r,cy-cos(a)*r
    d.line([p(233 if core else 252 if long else 263),p(278)],red if index<9 else ink,8 if core else 4 if long else 2)
    if core:d.text(p(319),str(index//20),ink,font(60),anchor="mm")
    if index:d.line([prev,p(277)],ink,3)
    prev=p(277)
d.text((322,216),"ЛАМП",ink,font(33),anchor="mm")
d.text((316,266),"ЛП   •   1983",red,font(20,"OpenSans-Semibold"),anchor="mm")
d.text((34,404),"М 420",ink,font(22),anchor="lm")
d.text((609,404),"4,5 В",ink,font(22),anchor="rm")
# A flat cardboard-wrapped 4.5 volt battery. Generic period markings.
x=656;y=0
d.rectangle((x,0,1023,466),"#e9b64d")
d.polygon([(x,364),(1024,269),(1024,430),(x,430)],fill="#9a4131")
d.rectangle((x,31,1023,93),ink)
d.text((842,57),"ЭЛЕМЕНТ",paper,font(43),anchor="mm")
d.text((842,166),"3336",ink,font(123),anchor="mm")
d.text((845,247),"4,5 В",ink,font(51),anchor="mm")
d.text((840,374),"ДО  12 • 99",paper,font(43),anchor="mm")
d.text((840,19),"–                 +",ink,font(44),anchor="mm")
for i in range(6):
    label(i*166,481,160,119,str(i+1),88,ink,"#e9d8b8","OpenSans-Semibold")
for i,c in enumerate(["1 + 2","2 + 3","4 + 6"]):
    label(i*340,614,328,112,c,77,"#34302c","#ece2ce","OpenSans-Semibold")
label(0,747,1017,111,"ПРОВЕРКА  ЛАМП    •    4,5  В",73,"#ded2ab","#252627")
label(0,878,575,118,"ИСПРАВНЫЕ",70,"#374763",paper,"LiberationSerif-Italic")
label(598,878,416,118,"–     4,5 В     +",61,"#eedcc1","#292824")
r=np.random.default_rng(95412)
a=np.asarray(im).astype(np.float32)
for w,amp in [(1024,5),(414,3),(105,2),(22,4),(9,6)]:
    z=r.normal(0,amp,(w,w)).astype(np.float32)
    a+=np.asarray(Image.fromarray(z).resize((1024,1024),Image.Resampling.BICUBIC))[:,:,None]
for _ in range(527):
    x,y=r.integers(0,1021,size=2)
    a[y:y+2,x:x+2]*=float(r.uniform(.39,1.3))
sheet=Image.fromarray(np.uint8(np.clip(a,0,255)))
sheet.save(base/"materials/benchprint.webp",lossless=True)

