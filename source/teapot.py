"""An original screen-printed rowan branch on a pale blue enamel teapot."""
from PIL import Image,ImageDraw,ImageFilter
import math,numpy as np,random
import materials as M
from materials import N,X,Y,fb,noise,blend,sat,c,grey,save,crackmap
from math import cos,sin,pi
M.rng=np.random.default_rng(1282)
random.seed(22142)
im=Image.new("RGB",(2048,1024),'#bad1ce')
d=ImageDraw.Draw(im)
def stroke(a,b,width=9,color='#675438'):
    d.line([a,b],fill=color,width=width)
def twig(x,y,theta,length,scale):
    dx=length*cos(theta);dy=length*sin(theta)
    stroke((x,y),(x+dx,y+dy),int(7*scale),'#4d6452')
    for s in [-1,1]:
        for i in range(6):
            a=theta+s*(.82+.08*sin(i*1.6))
            xx=x+dx*(.18+i*.149)
            yy=y+dy*(.18+i*.149)
            L=scale*(80+17*cos((i-2)*.7))
            w=L*.214
            outline=[]
            for j in range(30):
                u=j/29.;r=L*u;v=w*sin(u*pi)**.72*(1.07 if j%2==0 else .97)
                outline.append((xx+cos(a)*r-sin(a)*v,yy+sin(a)*r+cos(a)*v))
            for j in range(29,-1,-1):
                u=j/29.;r=L*u;v=-w*sin(u*pi)**.76*(.94 if j%2==0 else 1.06)
                outline.append((xx+cos(a)*r-sin(a)*v,yy+sin(a)*r+cos(a)*v))
            d.polygon(outline,fill=['#376050','#4b6c4a','#496e56','#305653'][(i+s)%4])
            stroke((xx,yy),(xx+cos(a)*L*.802,yy+sin(a)*L*.802),2,'#839369')
def bunch(x,y,r):
    pts=[]
    for k in range(20):
        a=k*2.399;u=k**.5*r*1.62
        qx=x+cos(a)*u;qy=y+sin(a)*u
        pts.append((qx,qy,r*(.93+.126*sin(k*2.56))))
        stroke((x-26,y-170),(qx,qy),3,'#6a533b')
    for j,(u,v,r1) in enumerate(pts):
        d.ellipse((u-r1,v-r1,u+r1,v+r1),fill=['#bf3723','#9e2822','#bf321b','#c24124'][j%4],outline='#9d3828',width=2)
        d.ellipse((u-r1*.58,v-r1*.71,u-r1*.33,v-r1*.48),fill='#f19239')
        d.ellipse((u+2,v+5,u+6,v+10),fill='#722d23')
for x in [490,1512]:
    stroke((x-224,421),(x+171,332),11)
    twig(x-99,396,-1.849,124,.69)
    twig(x+92,355,-.031,211,.84)
    twig(x-175,412,2.184,183,.883)
    twig(x+22,373,.68,151,.66)
    bunch(x-43,568,21.)
    bunch(x+215,631,16.)
for y,col,w in [(213,'#294c61',6),(802,'#294c61',9),(819,'#87673c',5)]:
    stroke((0,y),(2048,y),w,col)
a=np.asarray(im.resize((N,N),Image.Resampling.LANCZOS),'f')
macro=fb(5,192,.766);fine=fb(36,415,.83);grain=noise(N)
m=sat(((np.abs(Y-.519)-.417)*7.3+macro*.194+fine*.062+grain*.241-.99)*3.94)
a=blend(a+grey(macro*3.+fine*1.71+grain*1.73),c([63,49,42])+grey(grain*14),m)
save('rowan',a,.5+grain*.0033+fine*.0039-.055*m,.288+.037*macro+.049*fine+.421*m,1.482)

