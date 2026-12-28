"""Original ornament with stepped borders, abrash across the weft and worn tuft ends."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, scipy.ndimage as nd, random, math
from materials import OUT,save,grey,sat
from math import sin,cos,pi,tau
from age import source,bias,lum
random.seed(8951)
rng=np.random.default_rng(8951)
R=2048
W,H=2048,1112
ox='#2e2622';ecru='#e8cb9a';carmine='#862b1f';madder='#6d1c1a';navy='#273037';blue='#47616b';brick='#99452c';sage='#839285';ink='#241913';gold='#cf8847'
def diamond(d,x,y,w,h,col,trim=None,s=2):
    p=[(x-w,y),(x,y-h),(x+w,y),(x,y+h)]
    d.polygon(p,col)
    if trim:d.line(p+[p[0]],trim,width=s,joint='curve')
def flower(d,x,y,r,fill,bg=carmine,s=8):
    for k in range(s):
        a=k*tau/s
        ux,uy=cos(a),sin(a)
        v=[(x+r*(ux*u-uy*w),y+r*(uy*u+ux*w)) for u,w in [(.07,0),(.64,.222),(.84,.181),(1.,0),(.83,-.164),(.634,-.243)]]
        d.polygon(v,fill,outline=bg)
    diamond(d,x,y,r*.48,r*.48,bg,fill)
    d.ellipse((x-r*.16,y-r*.16,x+r*.16,y+r*.16),fill)
def star(d,x,y,r,fg,bg):
    pts=[]
    for j in range(16):
        a=j*pi/8
        rr=r if j%2==0 else r*.614
        pts.append((x+rr*cos(a),y+rr*sin(a)))
    d.polygon(pts,fg)
    flower(d,x,y,r*.67,bg,fg)
def medallion(d,x,y,width,height,palette):
    for j,(mul,col,trim) in enumerate(palette):
        w=width*mul;h=height*mul
        pts=[]
        for q in range(4):
            a=q*pi/2
            for k in range(29):
                u=k/28.
                s=0 if k%4==0 else (.029 if k%2==0 else .016)
                dx=cos(a)*(1-u+s)-sin(a)*(u+s)
                dy=sin(a)*(1-u+s)+cos(a)*(u+s)
                pts.append((x+w*dx,y+h*dy))
        d.polygon(pts,col)
        d.line(pts+[pts[0]],trim,4 if mul>.401 else 2)
def weave(filename,bg,fg,ground):
    im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
    cx=W/2;cy=H/2
    for y in range(154,962,49):
        for x in range(151,1873,49):
            i=(x//49+y//49)%4
            if i%2:
                diamond(d,x,y,23,21,fg,ground,2)
                flower(d,x,y,16,[ecru,brick,sage,gold][i],bg)
            else:flower(d,x,y,11,ground,bg)
    for x in [cx-484,cx,cx+484]:
        medallion(d,x,cy,292,366,[(1,navy,ecru),(.95,ground,brick),(.904,bg,ecru),(.866,fg,ox),(.72,ground,ecru),(.645,navy,gold),(.481,brick,ecru),(.359,bg,navy),(.31,ground,gold),(.239,fg,ox)])
        for j in range(20):
            a=j*tau/20
            c=cos(a);s=sin(a)
            f=.8/(abs(c)+abs(s))
            u=x+c*292*f;v=cy+s*366*f
            flower(d,u,v,21,ecru if j%2==0 else sage,navy)
            if j%2==1:star(d,x+c*162*f,cy+s*215*f,19,gold,bg)
        star(d,x,cy,69,navy,ecru)
        flower(d,x,cy,47,gold,brick)
        for sx in [-1,1]:
            for sy in [-1,1]:
                for j in range(3):flower(d,x+sx*(74+38*j),cy+sy*(304-41*j),19,[gold,ecru,sage][j],navy)
                u=x+sx*231;v=cy+sy*183
                diamond(d,u,v,61,74,ground,ecru,4)
                star(d,u,v,46,fg,navy)
                flower(d,u,v,24,brick,ecru)
    for sx in [-1,1]:
        for sy in [-1,1]:
            medallion(d,cx+sx*831,cy+sy*371,258,245,[(1,navy,ground),(.89,brick,ecru),(.79,navy,ox),(.689,ground,gold),(.48,fg,navy)])
            flower(d,cx+sx*796,cy+sy*351,53,ecru,navy)
    for m0,m1,base in [(0,22,navy),(22,64,fg),(64,82,bg),(82,152,ground),(152,181,fg),(181,189,navy)]:
        thick=m1-m0
        d.rectangle((m0,m0,W-m0-1,H-m0-1),outline=base,width=thick)
        d.rectangle((m0+3,m0+3,W-m0-4,H-m0-4),outline=gold,width=2)
        m=(m1+m0)/2
        for s in [-1,1]:
            for dir in [0,1]:
                length=(W if dir==0 else H)-2*m1
                n=max(3,round(length/(thick*.969)))
                for j in range(n):
                    u=m1+(j+.5)*length/n
                    x,y=(u,cy+s*(cy-m)) if dir==0 else (cx+s*(cx-m),u)
                    if thick>49:
                        diamond(d,x,y,thick*.434,thick*.434,bg if j%2 else navy,gold,3)
                        star(d,x,y,thick*.316,ecru if j%2 else gold,fg)
                    elif thick>24:flower(d,x,y,thick*.406,[gold,ecru,sage][j%3],navy)
                    else:diamond(d,x,y,5,5,ecru)
    im=im.resize((1322,732)).resize((R,R),Image.Resampling.BICUBIC)
    a=np.asarray(im,dtype='f')
    y,x=np.mgrid[:R,:R].astype('f')
    thread=5.6*np.sin(x*tau/3.11)+4.1*np.sin(y*tau/4.69)
    dye=nd.gaussian_filter(rng.normal(0,1,(R,1)).astype('f'),(.9,0),mode="wrap")
    rough=bias(nd.zoom(lum(source('poly_wool_herringbone')),2,order=1))
    fleece=bias(nd.zoom(lum(source('knitted_fleece')),2,order=1))
    pile=(.5*rough+.541*fleece+thread*.055)
    mist=nd.zoom(rng.normal(size=(32,32)).astype('f'),64,order=3)
    wear=sat(-mist*.164+pile*.064)
    a=a*(.924+grey(dye*.066+mist*.052))+grey(thread+23*wear+pile*14)
    h=.468+pile*.089+thread*.006+np.mean(a,axis=-1)*.00043
    save(filename,a,h,.873-.044*wear+.021*rough,1.255)
if __name__=='__main__':weave('rug',madder,brick,blue)
