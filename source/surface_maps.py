"""Build the new yard materials for Do Rassveta. No network or stock photos."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT=Path(__file__).resolve().parents[1]
MAT=ROOT/"game/assets/materials"
def channel(a):
    return np.clip(np.rint(a),0,255).astype('uint8')

def save(name,albedo,height,rough,depth=1.0,*,destination=MAT):
    """Output sRGB base, tangent-space normal (+Y) and packed linear AO/R/M.
    The input relief is unitless. depth is the slope multiplier, not displacement.
    """
    assert albedo.ndim==3 and albedo.shape[2]==3
    assert albedo.shape[:2]==height.shape==rough.shape
    assert all(np.isfinite(a).all() for a in (albedo,height,rough))
    destination.mkdir(parents=True,exist_ok=True)
    blur=lambda r:ndi.gaussian_filter(height.astype('f'),r,mode="wrap")
    h=blur(.56)
    dx=ndi.sobel(h,axis=1,mode="wrap")*(depth/8)
    dy=ndi.sobel(h,axis=0,mode="wrap")*(depth/8)
    n=np.stack((-dx,dy,np.ones_like(h)),axis=-1)
    n/=np.sqrt(np.sum(n*n,axis=-1,keepdims=True))
    ao=(1-np.maximum(blur(2.2)-h,0)*.89-np.maximum(blur(10.)-h,0)*.54).clip(.59,1.)
    orm=np.stack([ao,rough.clip(.05,.99),np.zeros_like(ao)],axis=-1)
    for k,data in (("color",albedo),("normal",127.5*(n+1)),("orm",255*orm)):
        path=destination/(name+"_"+k+".webp")
        options={"lossless":k!="color","quality":94,"method":5}
        Image.fromarray(channel(data)).save(path,**options)
        with Image.open(path) as check:
            assert check.size==(height.shape[1],height.shape[0])
            assert check.mode=="RGB"

def shovel_surface():
    size=1024
    rng=np.random.default_rng(99847)
    shape=(size,size)
    y,x=np.indices(shape,dtype=np.float32)
    def noise(count):
        raw=rng.standard_normal((count,count)).astype('f')
        return ndi.map_coordinates(raw,(y*count/size,x*count/size),order=3,mode="grid-wrap")
    # Scuffs in moulded plastic. Two directional abrasion patterns and a waxy skin.
    a=Image.new("L",shape)
    pen=ImageDraw.Draw(a)
    for i in range(510):
        u,v=rng.uniform(0,size,2)
        theta=rng.normal(.22,.6) if i<420 else rng.uniform(0,6.283)
        length=float(np.clip(rng.exponential(scale=18.),1.,122.))
        off=np.sin(theta)*length,np.cos(theta)*length
        for du in (-size,0,size):
            for dv in (-size,0,size):
                pen.line([(u+du,v+dv),(u+du+off[0],v+dv+off[1])],
                         fill=40+(i*137)%210,width=1+(i%13==0))
    cut=ndi.gaussian_filter(np.asarray(a,'f')/255,.53,mode="wrap")
    fleck=np.clip(noise(595)-1.9,0,1)
    dirt=ndi.gaussian_filter(np.clip(noise(56)+noise(197)*.6-1.6,0,1),.68,mode='wrap')
    coarse=noise(6)*.66+noise(24)*.27+noise(185)*.12
    grit=noise(872)
    surface=(1+coarse*.058+grit*.025-.23*dirt-.24*fleck)
    abrasion=np.clip(cut*1.25,0,.68)[:,:,None]
    red=np.array([173,50,37],dtype='f')
    white=np.array([211.,167.,128.],dtype='f')
    rgb=surface[:,:,None]*(red+(white-red)*abrasion)
    relief=.54+grit*.021+coarse*.012-.13*cut-.044*fleck
    save("misha_red",rgb,relief,.42+coarse*.043+grit*.026+cut*.3+dirt*.1,1.8)

def paper_surface():
    directory=ROOT/"source/paper"
    paper=Image.open(directory/"misha.png").convert("RGB")
    art=np.asarray(paper.resize((1024,1024),Image.Resampling.LANCZOS),'f')
    v,u=np.indices((1024,1024),dtype='f')
    grain=np.random.default_rng(6337).normal(0,.009,u.shape)
    wax=np.maximum(0,(np.ptp(art,axis=2)-57)/176)
    fold=.018*np.tanh((v-542+2*np.sin(u*.012))/2.7)
    ridge=-.075*np.exp(-((v-542+2*np.sin(u*.012))/3.)**2)
    height=.5+grain+wax*.024+ridge+fold
    save("misha_page",art,height,.86-.15*wax+grain,.89)
if __name__=="__main__":
    shovel_surface()
    paper_surface()
