"""До рассвета. Authored tileable PBR maps in metres. ORM uses B for height."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, scipy.ndimage as nd, random, math, sys
OUT=Path(__file__).resolve().parents[1]/'game/assets/materials'
OUT.mkdir(exist_ok=True)
N=1024
Y,X=np.mgrid[:N,:N].astype('f')/N
def noise(nx,ny=None):
    ny=ny or nx
    s=rng.standard_normal((ny,nx),dtype=np.float32)
    if nx==N and ny==N:return s
    return nd.map_coordinates(s,[Y*ny,X*nx],order=3,mode='grid-wrap')
def fb(n=4,end=512,t=0.66,skew=1):
    out=np.zeros((N,N),'f')
    while n<=end:
        out=out*t+noise(n,max(2,int(n*skew)))*(t**(math.log2(n/4)*2))
        n*=2
    return (out-out.mean())/out.std()
def sat(a):return np.clip(a,0,1)
def c(a):return np.array(a,dtype='f')
def blend(a,b,t):
    t=sat(t)[:,:,None]
    return a*(1-t)+b*t
def grey(a):return a[:,:,None]
def crackmap(count):
    im=Image.new('L',(N,N))
    d=ImageDraw.Draw(im)
    def draw(x,y,a,length,r):
        for i in range(length):
            a+=random.gauss(0,.21)
            t=random.uniform(2,12)
            k=a+random.gauss(0,.41)
            u,v=x+math.cos(k)*t,y+math.sin(k)*t
            for dx in (-N,0,N):
                for dy in (-N,0,N):
                    d.line((x+dx,y+dy,u+dx,v+dy),fill=int(random.uniform(.65,1)*r),width=1+(r>175))
            x,y=u%N,v%N
            if r>105 and random.random()<.07:draw(x,y,a+random.choice([1,-1]),random.randrange(5,26),r*.55)
    for _ in range(count):draw(random.randrange(N),random.randrange(N),random.random()*6.28,random.randint(9,73),random.randint(120,205))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.6)),'f')/255
def save(t,a,h,r,depth=1,extra=0):
    f=nd.gaussian_filter(h,.7,mode='wrap')
    x=(np.roll(f,1,1)-np.roll(f,-1,1))*depth
    y=(np.roll(f,-1,0)-np.roll(f,1,0))*depth
    norm=np.stack([x,y,x*0+1],2)
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    ao=1-sat((nd.gaussian_filter(h,5.,mode='wrap')-h)*1.3+extra)*.83
    for key,data,q in [('color',a,92),('normal',127.5*(norm+1),94),('orm',255*np.stack([ao,sat(r),sat(h)],axis=-1),90)]:
        Image.fromarray(np.uint8(np.clip(data,0,255))).save(OUT/f'{t}_{key}.webp',quality=q,method=4)
    print(t,flush=True)
def create(t):
    global rng
    seed=279+sum(ord(a)*(i+7) for i,a in enumerate(t))
    rng=np.random.default_rng(seed); random.seed(seed)
    macro,med,fine,grain=fb(3,96),fb(20,640,.8),noise(480),noise(N)
    v=macro*6+med*5+fine*3+grain*3
    h=.51+v*.003; r=.77+v*.004
    if t in ('panel','render','stairs','paint'):
        run=fb(43,420,.73,.063)
        runs=sat(run*.65+macro*.4-.51)
        cracks=crackmap(8 if t=='panel' else 4)
        grit=sat((noise(300)+grain*.28+med*.24-1.63)*1.35)
        a=c({'panel':[192,186,176],'render':[230,221,197],'stairs':[158,149,138],'paint':[69,136,117]}[t])+grey(v*1.12-runs*27-grit*34-cracks*90)
        if t=='paint':
            peel=sat((fb(12,512,.83)+.35*med+.17*grain-1.8)*3.5)
            a=blend(a,c([210,190,155])+grey(v),peel)
            a-=grey(nd.maximum_filter(peel,4,mode='wrap')-peel)*24
            h-=peel*.19;r=.55+v*.006+peel*.3
        save(t,a,h-cracks*.33-grit*.16,r,1.25)
    if t in ('metal','iron'):
        streak=fb(95,400,.6,.07)
        rust=fb(4,512,.81)+med*.53+grain*.16+streak*.22
        patch=sat((rust-(1.95 if t=='iron' else 2.95))*3)
        a=blend(c([222,222,219])+grey(v*.63+streak*6),c([104,70,50])+grey(v*1.75),patch)
        a-=grey(nd.maximum_filter(patch,5,mode='wrap')-patch)*48
        save(t,a,.47+grain*.017-patch*.14+np.sin(X*math.tau*48)*.006,.4+.45*patch+v*.004,.9)
    if t in ('asphalt','snow','slush','ice'):
        fld=fb(6,384,.89)
        if t=='asphalt':
            patch=sat((fb(3,160,.69)+med*.08-.86)*8)
            cracks=crackmap(11)
            rocks=sat((fine-.3)*2)
            wet=sat(.46+macro*.46+med*.09)
            a=c([87,85,83])+grey(v*.76+rocks*16-patch*12-cracks*55-wet*10)
            save(t,a,.52+rocks*.052+v*.003+patch*.11-cracks*.25,.69-wet*.5+fine*.07,1.45)
        else:
            k=['snow','ice','slush'].index(t)
            dents=sat((fld+med*.3-.85)*.9)
            tracks=np.zeros_like(X)
            if k:
                for i in range(150 if k==1 else 290):
                    u,w=rng.random(2)
                    p=(X-u+.5)%1-.5;q=(Y-w+.5)%1-.5
                    s=rng.normal(0,.32)
                    tracks+=sat(1.2-((p-s*q)/.022)**2-((q+s*p)/.047)**2+fine*.24)*rng.uniform(.2,.56)
            tracks=sat(tracks)
            a=c([[238,241,244],[184,181,176],[141,130,115]][k])+grey(v*[.38,.9,1.34][k]-dents*17-tracks*[0,37,43][k]+grain*4)
            save(t,a,.55+fine*.036+grain*.021+macro*.05+fld*.042-dents*.07-tracks*.19,[.83,.32,.49][k]+med*.044-tracks*.17,[1.1,1.33,1.94][k])
    if t=='wood':
        p=fb(5,160,.63,.24)
        ring=np.sin((X*98+macro*.61+p*.63)*math.tau)
        lines=fb(268,540,.65,.018)
        grain1=fb(38,512,.83,.05)
        chip=sat((-grain1*.6-med*.45-1.16)*1.8)
        a=c([172,122,78])+grey(v*.5+lines*10+grain1*13+ring*6)
        a=blend(a,c([167,153,130])+grey(v),chip)
        save(t,a,h+grain1*.039+lines*.035+ring*.017-chip*.093,.61+med*.048+chip*.11,1.32)
    if t in ('brick','tile','ceramic'):
        nx,ny={'brick':(8,24),'tile':(10,10),'ceramic':(8,8)}[t]
        j=.00055*med
        yy=(Y+j)*ny
        xx=(X+j)*nx+np.floor(yy)*(.5 if t=='brick' else 0)
        dt=np.minimum(np.abs(xx%1-.5)*-1+.5,(.5-np.abs(yy%1-.5))*nx/ny)/nx
        ix=(np.floor(xx)%nx).astype(int);iy=(np.floor(yy)%ny).astype(int)
        hue=rng.uniform(-1,1,(nx,ny))[ix,iy].astype('f')
        a=c([162,94,64] if t=='brick' else [193,175,146] if t=='tile' else [224,223,209])+grey(v*.79+hue*23)
        grout=sat(1.1-(dt-(.0023 if t=='brick' else .0007))*990)
        if t=='tile':a=blend(a,c([110,96,80])+grey(v),((ix+iy)%2)*.63)
        if t=='ceramic':
            flowers=sat(1.2-np.abs(np.hypot(xx%1-.5,yy%1-.5)-.26)*36)
            a=blend(a,c([85,158,171])+grey(v),flowers*((ix+iy)%3==1))
        a=blend(a,c([145,137,119])+grey(v),grout)
        cracks=crackmap(6)
        save(t,a-grey(cracks*80),.5+hue*.049+v*(.004 if t=='brick' else .001)-grout*.21-cracks*.2, (.79 if t=='brick' else .45)+med*.07+grout*.2,1.65)
    if t=='cloth':
        weave=np.cos(X*math.tau*260)*np.sin(Y*math.tau*260)*16
        save(t,c([231,228,224])+grey(v*.73+weave),h+weave*.003,r,1.3)
    if t=='glass':
        drips=fb(158,416,.68,.056)
        rim=sat(1-np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y))*5+med*.13+macro*.15)
        a=c([124,145,149])+grey(v+drips*14+rim*58)
        save(t,a,h+drips*.036,.18+rim*.42+med*.04,.8)
    if t=='paper':
        fold=np.exp(-np.abs(X-.5)*124)+np.exp(-np.abs(Y-.5)*170)
        save(t,c([231,223,194])+grey(v*.7-fold*12),h-fold*.14,r,.54)
    if t in ('fabric','wallpaper','rug'):
        xx=X*8;yy=Y*6
        cx=xx%1-.5;cy=yy%1-.5
        s=np.sin(xx*math.tau);g=np.cos(yy*math.tau)
        border=sat(1-np.abs(np.abs(cx)+np.abs(cy)-.43)*22)
        flower=sat(1.1-(np.hypot(cx,cy)-np.sin(np.arctan2(cx,cy)*6)*.06)*6)
        if t=='wallpaper':
            a=blend(c([217,194,156])+grey(v*.6),c([161,133,97])+grey(v),.65*border+.92*flower+.17*g*s)
        elif t=='fabric':
            a=blend(c([184,85,58])+grey(v*.6),c([235,222,203])+grey(v),((cx>0).astype('f')+(cy>0).astype('f'))*.5)
        else:
            a=blend(c([118,38,27])+grey(v),c([233,173,93])+grey(v),border+flower)
            a=blend(a,c([38,49,57])+grey(v),sat(1-np.abs(s*g)*6))
        save(t,a,h+grain*.045,r,1.12)
    if t=='bark':
        lines=fb(36,500,.8,.12)
        a=c([109,96,85])+grey(v*1.26+lines*25)
        save(t,a,h+lines*.12,r,2)
if __name__=='__main__':
    for t in sys.argv[1:] or 'snow panel iron wood asphalt metal glass brick ice slush render stairs paint tile ceramic cloth paper fabric wallpaper rug bark'.split(): create(t)
