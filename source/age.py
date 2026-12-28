"""CC0 sampled aggregates married to original procedural dirt/paint/damage maps.
Run after materials.py. Asset URLs, creators and licences in CREDITS.md."""
import materials as M
import math,random,os,sys,subprocess
from pathlib import Path
from PIL import Image,ImageDraw, ImageFilter
import numpy as np,scipy.ndimage as nd
from materials import N,X,Y,fb,noise,blend,sat,c,grey,save,crackmap
M.rng=np.random.default_rng(98899)
random.seed(5269)
CACHE=M.OUT.parents[2]/'.cc0'
CACHE.mkdir(exist_ok=True)
def source(name,typ='diff',size=1):
    path=CACHE/(name+'_'+typ+str(size)+'.jpg')
    url=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{size}k/{name}/{name}_{typ}_{size}k.jpg'
    if not path.exists():subprocess.check_call(['curl','--retry','2','-fsSL',url,'-o',str(path)])
    im=Image.open(path).convert('RGB')
    if im.size!=(size*1024,size*1024):im=im.resize((size*1024,size*1024),Image.Resampling.LANCZOS)
    return np.asarray(im,'f')
def lum(a):return np.mean(a,axis=-1)
def bias(t):
    return (t-np.mean(t))/max(1.,np.std(t))
def fields():
    macro,sharp,dribble,grain=fb(3,168,.79),fb(32,1024,.86),fb(74,660,.76,.083),noise(N)
    return macro,sharp,dribble,grain
def core():
    a=source('dirty_concrete');a1=source('cracked_concrete_wall');a2=source('concrete_layers')
    v1=lum(a);v2=lum(a1);v3=lum(a2)
    macro,sharp,dribble,grain=fields()
    pits=sat((-bias(v1)-.39+sharp*.34)*.69)
    fissure=sat((-bias(v2)-.21+macro*.58)*.96)
    streak=sat((dribble-.4)*.68)
    cracks=crackmap(12)+.32*sat(-bias(v3)-.3)
    wall=blend(a+grey(32+sharp*3+grain*3),a2+42,sat(.42*macro+.06))
    wall=blend(wall,a1*.82,sat(fissure-.22))
    wall-=grey(pits*12+streak*24+cracks*49)
    h=.55-pits*.19-fissure*.13+sharp*.044-cracks*.24+grain*.018
    save('aged',wall,h,.84+sharp*.075,1.92)
    a3=source('wood_peeling_paint_weathered')
    bare=sat((a3[:,:,0]-a3[:,:,2]+4)*.026)
    enamel=blend(c([204,199,179])+grey((lum(a3)-65)*.65+sharp*2.8),a3*.74,bare)
    save('joinery',enamel,h*.25+.44-bare*.21+grain*.013,.61+bare*.24+grain*.06,1.52)
    rust=source('rusty_metal_03');r=sat((128-lum(rust))*.024)
    chips=source('painted_concrete')
    a4=lum(chips);corrosion=sat((bias(a4)-.84)*1.56+macro*.47)
    base=c([189,190,181])+grey((v1-125)*.65+sharp*5)
    w=blend(base,rust*c([.8,.65,.61]),sat(corrosion+r*.41))
    save('oxidized',w,.54+sharp*.03-corrosion*.16-r*.063+grain*.014,.49+corrosion*.33+grain*.07,1.34)
    # Painted plaster damaged on the edges of the reveal.
    flake=sat((bias(a4)-.97)*1.95)
    flake=np.maximum(flake,sat((macro+sharp*.38-1.16)*3))
    coat=blend(c([61,123,106])+grey((a4-73)*.55+dribble*5+sharp*5),a1*.91,flake)
    coat-=grey(nd.maximum_filter(flake,5,mode='wrap')-flake)*41
    save('flaked',coat,.52+sharp*.014+grain*.015-flake*.18-cracks*.11,.52+sharp*.11+flake*.24,2.)
    # A 2K surface with three uncorrelated distributions. The UV drifts between world sections.
    aa=source('dirty_concrete',size=2)
    bb=source('cracked_concrete_wall',size=2)
    cc=source('concrete_layers',size=2)
    def up(x):return np.asarray(Image.fromarray(x.astype('f')).resize((2048,2048),Image.Resampling.BICUBIC))
    f=up(fb(5,512,.73));wear=up(fb(12,1024,.74))
    t=sat((-bias(lum(bb))*.74+f*.66+wear*.34-.71)*2.3)
    rough=c([177,169,151])+grey((lum(aa)-138)*.94+up(dribble)*7+wear*3.8)
    rough=blend(rough,c([176,174,165])+grey((lum(cc)-118)*1.03),sat(f*.57+.31))
    cement=blend(rough,bb*c([.82,.806,.77]),t)
    fissure=up(crackmap(14))
    cement-=grey(fissure*57)
    h=.57+np.clip((lum(aa)-136)*.0027,-.27,.11)-t*.145-fissure*.25
    save('weather',cement,h,.81+wear*.055,2.16)
def seams():
    # Four different splatter masks aligned with 3 m panels. Channels are grime, oxidised runoff, repair mortar.
    sheet=np.zeros((2048,2048,3),'f')
    for k in range(4):
        a,b,flow,f=fields()
        vert=fb(86,612,.57,.03);hor=None
        x=X*3;y=Y*3
        seamx=np.minimum(x,3-x);seamy=np.minimum(y,3-y)
        joint=np.minimum(seamx,seamy)
        mask=sat((.054+a*.013+f*.004+b*.008+flow*.004-joint)*175)
        profile=np.exp(-joint*13.)*.66+np.exp(-joint*5.)*.24
        moss=sat(a*.49+.63)
        dust=sat(profile*(.62+flow*.32+a*.17)+.46*moss*sat(.54*b-.36)+sat(-a-.99)*.35)
        rust=dust*.12
        # Water from a failing sill and both of its crumbling end plugs.
        width=[1.77,1.52,1.52,1.77][k]
        ledge=np.maximum(0,y-2.115)
        under=sat(ledge*94)
        for sign in (-1,1):
            d=np.abs(x-1.5-.5*width*sign+flow*.004)
            dd=np.exp(-d*16.)
            dirt=sat(.45+vert*.37+flow*.26+b*.122)
            drip=under*dd*(dirt+.46)*np.exp(-ledge*2.)
            dust+=drip*.78;rust+=drip*.73
            dust+=np.exp(-d*9.)*.31*sat((y-.5)*21)*sat((2.09-y)*19)
        dust+=under*np.exp(-ledge*4.9)*sat((width*.5+.16-np.abs(x-1.5))*19)*(.57+vert*.29+flow*.11)
        dust+=np.exp(-y*4.)*sat((1.61*vert+.7)*.53)*(.33+.6*moss)
        # Repaired patches intentionally irregular
        patch=mask*sat((a+1.16)*2.)
        for i in range(3):
            px=random.choice([random.uniform(.02,.66),random.uniform(2.33,2.98)])
            py=random.uniform(.03,2.94)
            dist=np.hypot((px-x)*random.uniform(.6,1.5),(py-y)*random.uniform(.5,1.2))
            q=sat((random.uniform(.057,.22)+b*.017+f*.006+a*.031-dist)*78)
            patch=np.maximum(q*.96,patch)
        dust+=.36*(nd.maximum_filter(patch,7)-patch)
        tr=np.stack([sat(dust),sat(rust),sat(patch)],axis=-1)*255
        sheet[k//2*N:(k//2+1)*N,k%2*N:(k%2+1)*N]=tr
    Image.fromarray(sheet.astype('uint8')).save(M.OUT/'joints.webp',quality=93)
if __name__=='__main__':core();seams()
