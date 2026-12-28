from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
from math import sin,cos,pi
import random
R=random.Random(341);r=R.uniform
im=Image.new("RGBA",(1536,1536))
d=ImageDraw.Draw(im)
def sprig(x,y,a,L,w,k):
    ex,ey=x+cos(a)*L,y+sin(a)*L
    d.line((x,y,ex,ey),fill=(76,70,46,255),width=w)
    n=round(L/(34 if k else 4))
    for j in range(n):
        p=(j+.3)/n
        u=x+(ex-x)*p;v=y+(ey-y)*p
        for side in [-1,1]:
            a2=a+side*r(.46,1.22)
            l=(.11+.25*(1.-p)**.7)*L
            if k:sprig(u,v,a2,l*r(.72,1.11),max(2,int(w*.52)),k-1)
            else:
                l2=r(14,51)*(1-.48*p)
                dx=u+cos(a2)*l2;dy=v+sin(a2)*l2
                t=r(.53,1.42)
                d.line((u,v,dx,dy),fill=(int(38*t),int(74*t),int(62*t),255),width=R.randint(3,7))
        if k==0 and r(0,1)<.118:
            w1=r(6,24)
            d.ellipse((u-w1,v-w1,u+w1,v+w1),fill=R.choice(['#f2f0e8','#a3b4b7','#d6e2e7']))
sprig(768,1518,-pi*.5,1442,21,2)
im.resize((1024,1024),Image.Resampling.LANCZOS).save(Path(__file__).resolve().parents[1]/'game/assets/materials/needles.webp',quality=92)
