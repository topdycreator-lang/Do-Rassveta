"""Wear in the skating lanes and hand-painted plywood hockey boards. All maps wrap."""
import math
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage as ndi
from surface_maps import save

size=1024
random=np.random.default_rng(128007)
U,V=np.meshgrid(np.arange(size,dtype='f')/size,np.arange(size,dtype='f')/size)
def field(n, m=None):
    f=random.standard_normal((m or n,n)).astype('f')
    return ndi.map_coordinates(f,[V*f.shape[0],U*f.shape[1]],mode='grid-wrap',order=3)
def smooth(m,sigma): return ndi.gaussian_filter(m,sigma,mode='wrap')
def clip(m):return np.clip(m,0.,1.)
def color(k,r,g,b):
    return k[:,:,None]*np.asarray([r,g,b],dtype='f')
def mix(a,b,x):
    return a+(b-a)*clip(x)[:,:,None]
def draw_paths(density,scrapes=False):
    # A two-pass downsample keeps narrow cuts visible at glancing angles.
    s=size*2
    canvas=Image.new("L",(s,s))
    draw=ImageDraw.Draw(canvas)
    rnd=random.uniform
    for _ in range(density):
        x,y=rnd(0,s,2)
        theta=rnd(0,math.tau)
        c,sn=math.cos(theta),math.sin(theta)
        if scrapes:
            l,w=rnd(10,95),rnd(.4,2.1)
            curv=rnd(-2,2)
            rings=1
        else:
            l,w=rnd(85,970),rnd(.72,2.6)
            curv=rnd(-.19,.19)*l
            rings=2 if random.random()<.66 else 1
        for rail in range(rings):
            pts=[]
            for t in np.linspace(-.5,.5,34 if not scrapes else 11):
                u=t*l
                v=curv*(4*t*t-1)+random.normal(0,.35 if not scrapes else 1.4)+rail*2.9
                pts.append((x+c*u-sn*v,y+sn*u+c*v))
            col=int(rnd(36,214))
            for a in (-s,0,s):
                for b in (-s,0,s):
                    pp=[(round(a+j),round(b+k)) for j,k in pts]
                    if (max(p[0] for p in pp)>=0 and min(p[0] for p in pp)<s and
                        max(p[1] for p in pp)>=0 and min(p[1] for p in pp)<s):
                        draw.line(pp,fill=col,width=round(w),joint="curve")
    return np.asarray(canvas.resize((size,size),Image.Resampling.LANCZOS),dtype='f')/255.

def skating():
    marks=draw_paths(245)
    coarse=field(6)*.52+field(2)*.24+field(25)*.21+field(51)*.1
    snow=clip((coarse+field(124)*.16+field(608)*.17-.33)*2.1)
    snow=smooth(snow,.77)
    daub=clip(.23+smooth(marks,4.2)*4.4+field(13)*.11+coarse*.31)
    # Frozen air bubbles under the surface.
    foam=smooth(clip((field(552)-2.15)*2),.95)
    cut=smooth(marks,1.35)
    rgb=mix(color(1+coarse*.07,105,129,140),[176,191,197],daub)
    rgb=mix(rgb,[209,218,221],snow*.69)
    rgb=mix(rgb,[245,250,255],clip(marks*1.16+cut*.92+foam*.9))
    rgb+=color(field(780)*2.2,1,1,1)
    h=.43+coarse*.051+field(21)*.012+field(78)*.007+snow*.031-marks*.17+cut*.062
    rough=.19+daub*.12+cut*.51+snow*.19+marks*.15+field(392)*.02
    save("rinkice",rgb,clip(h),clip(rough),depth=1.42)

def boards():
    # Paint scoured by sticks and pucks. Longitudinal fibres appear under the paint.
    grain=field(8,390)*.46+field(6,123)*.39+field(36,678)*.37
    dent=draw_paths(888,True)
    fine=field(882)
    flake=(field(28)+field(76)*.79+field(210)*.44+field(537)*.32)
    wear=clip((flake-.49*grain+dent*3.1-2.37)*3.1)
    worn=(smooth(wear,1.9)-wear).clip(0,1)
    wood=color(1+.1*grain+fine*.039,138,104,75)
    base=color(1+field(4)*.044+field(63)*.018+grain*.022+fine*.024,172,174,157)
    base=mix(base,[73,72,66],worn*.77)
    rgb=mix(base,wood,wear)
    rub=smooth(clip((field(13,40)+field(33,100)*.36+fine*.12-2.25)*1.51),.83)
    rgb=mix(rgb,[54,55,49],clip(dent*1.03+smooth(dent,4)*2+rub*.64))
    h=.5+grain*.019+fine*.008-wear*.122-worn*.04-dent*.052
    rough=.62+wear*.22+grain*.044+field(107)*.044-rub*.08
    save("plank",rgb,clip(h),clip(rough),depth=1.94)
if __name__=="__main__":
    skating()
    boards()
