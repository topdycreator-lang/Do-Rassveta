"""World-space ground cover, contact and tire masks. Scale ~7.8 cm / sample."""
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import numpy as np, math,random,json
import scipy.ndimage as nd
from materials import sat
out=Path(__file__).resolve().parents[1]/'game/assets/materials'
random.seed(215)
rng=np.random.default_rng(826)
N=2048;S=N/160
def noise(n,m=None):
    m=m or n
    return np.asarray(Image.fromarray(rng.normal(size=(n,m)).astype('f')).resize((N,N),Image.Resampling.BICUBIC))
def p(a):return tuple(round((v+80)*S) for v in a)
def dots(a,fill): 
    return 0
road=Image.new("L",(N,N));path=road.copy();ao=road.copy();mud=road.copy();tracks=road.copy()
def line(img,pts,w,color=255):
    d=ImageDraw.Draw(img)
    d.line([p(a) for a in pts],color,int(w*S),joint='curve')
    for a in pts:
        x,y=p(a);r=w*S*.5
        d.ellipse((x-r,y-r,x+r,y+r),fill=color)
def box(img,x,z,w,h,c):
    ImageDraw.Draw(img).rectangle((*p((x-w/2,z-h/2)),*p((x+w/2,z+h/2))),c)
def patch(img,x,z,w,h,c):
    ImageDraw.Draw(img).ellipse((*p((x-w/2,z-h/2)),*p((x+w/2,z+h/2))),c)
# Main road and the two old asphalt driveways
line(road,[(-90,56.7),(90,56.7)],8.45)
for x in [-30,30]:
    line(road,[(x,29),(x,-21)],5.4,179)
    for z in [28,-20]:line(road,[(-30,z),(30,z)],5.3,162)
for x in [30,-37]:
    line(road,[(x,55),(x,32)],5.75,205)
line(road,[(-37,32),(-30,27)],5.,182)
line(road,[(-31,-20),(-31,-39),(-12,-39)],4.1,123)
line(path,[(-77,49.9),(76,49.9)],2.39,231)
line(path,[(-34,50.7),(-28,50.4),(-21,48),(-7.4,42),(-4.4,39)],2.05)
line(path,[(-6.2,40.7),(-15.41,41.1),(-17.34,36.72),(-16.7,27.48),(-14.87,18),(-9,10.73),(-5.9,2.9),(-4.45,-4.67),(-2.39,-10.93),(3.96,-18.4),(4,-27)],1.88)
line(path,[(10,48.4),(11.3,30),(11.3,21.5),(8,7),(4,-2),(4,-19)],1.61)
line(path,[(-4.92,-4),(-13,-12),(-18,-17),(-31,-21),(-34.67,-39),(-35.79,-41)],1.3)
line(path,[(4,-3),(-7,-5),(-15,-3),(-30,0),(-39,0)],1.12)
for s in [-1,1]:
    line(path,[(s*38,37),(s*38,-24)],2.14)
    for z in [33,21,9,-3,-15]:line(path,[(s*42,z+1.5*s),(s*34,z),(s*29,z+2)],1.51)
    for z in [21,-13]:line(path,[(30,z),(-30,z+1)],1.45)
line(path,[(-30,-24),(34,-24)],1.6)
line(path,[(-42,63),(36,63)],1.56)
line(path,[(-32,48.7),(-25,48.7)],2.5)
line(path,[(-30,48.4),(-29,41.5),(-29,30)],1.15)
line(path,[(-41,-38),(-39,-54),(8,-53),(28,-49),(33,-19)],1.05)
line(path,[(-15,-25),(-15,-40),(-11,-46),(-11,-57)],1.04)
# Road grit and two wheel gauges
for z in (54.55,58.52):
    for side in (-1,1):
        for i in range(6):
            off=random.gauss(0,.18)
            line(tracks,[(j,z+side*.834+off+.148*math.sin(j*.084+i)) for j in range(-84,90,2)],.29,random.randint(155,255))
    line(mud,[(-80,z-1.58),(80,z-1.58)],.87,145)
for x in (-30,30):
    for k in [-1,1]:
        line(tracks,[(x+.81*k+math.sin(j*.34)*.29,j) for j in range(-21,30)],.4,211)
        for z in [-20,28]:line(tracks,[(i,z+.81*k+math.sin(i*.31)*.32) for i in range(-30,31)],.36,201)
for i in range(400):
    patch(mud,random.uniform(-60,60),random.choice([52.55,56.37,60.78])+random.uniform(-.54,.54),random.uniform(.2,3.2),random.uniform(.08,.77),random.randint(81,229))
# Broad static visibility under buildings and contact term beneath props.
forms=[(-48,9,12.1,60),(48,9,12,60),(-8,72,72,12),(-26,-64,48,12),(4,-33,60,12),
       (-30.3,49.2,6.24,1.765),(-20.5,45.25,3.54,2.78),(-24.5,47.4,1.24,1.06),(-5,35,19.0,10.1),
       (-35,-44,19.35,6),(-5,-4,2.9,2.9)]
data=out.parents[2]/'source/layout.json'
if data.exists():
    layout=json.loads(data.read_text())
    for item in layout['cars']:
        x,z,yaw=item[1:4];h,w=(4.48,1.94) if abs(math.cos(math.radians(yaw)))>.8 else (1.97,4.42)
        forms.append((x,z,w,h));patch(mud,x,z,w+2,h+2,174)
    for item in layout['trees']:forms.append((item[1],item[2],.93,.93))
for x,z,w,h in forms:box(ao,x,z,w,h,255)
def arr(im):return np.asarray(im,'f')/255
roughiness=noise(754);coarse=noise(124);fine=noise(N);mid=noise(318)
v=coarse*.41+mid*.39+roughiness*.31+fine*.29
tires=nd.gaussian_filter(arr(tracks),.73)
dirt=nd.gaussian_filter(arr(mud),1.)
a=nd.gaussian_filter(arr(path),3.45);packed=sat(a*(.9+v*.21)+sat(2*a)*v*.18)
r=nd.gaussian_filter(arr(road),2.3)
asphalt=sat(r*(.93+v*.17)+tires*.91-dirt*.23)
slush=sat(dirt*(.78+v*.46)+r*(.37+v*.16)-tires*.74+packed*.084)
contact=arr(ao)
shadow=sat(nd.gaussian_filter(contact,16)*.63+nd.gaussian_filter(contact,3.2)*.58+nd.gaussian_filter(contact,.8)*.36)
shadow+=sat(r*.085)+sat(v*.063)
mask=np.stack([packed,asphalt,slush,1-sat(shadow)*.91],axis=2)
Image.fromarray(np.uint8(mask*255)).save(out/'street_mask.webp',lossless=True,method=2)
# Decal with winter boot tread, broken up at the outer ridges.
im=Image.new('L',(256,512))
d=ImageDraw.Draw(im)
d.rounded_rectangle((46,26,210,290),84,118)
d.rounded_rectangle((50,330,207,476),49,157)
for i in range(9):
    y=39+29*i;x=49+max(0,3-i,i-6)*14
    d.line((x,y,128,y+19,256-x,y),255,13)
for y in range(356,457,26):
    d.line((63,y,195,y),255,14)
im=im.filter(ImageFilter.GaussianBlur(4))
img=Image.new('RGBA',im.size,'#2e3540');img.putalpha(im);img.save(out/'sole.webp',lossless=True)
