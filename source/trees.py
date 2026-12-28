"""Volume-grown bare elms, poplars and shrubs. Gravity-pruned limbs and real snow ridges."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(841)
rr=random.uniform
def grow(k,far):
    p=Mesh(('DistantTree' if far else 'Tree')+str(k))
    bark='bark/b9b3ad' if k!=1 else 'bark/e9e0c8'
    up=V((0,1,0))
    def limb(a,d,L,r,h,depth):
        a=V(a);d=V(d).normalized()
        tip=a+d*L
        if depth>=1 or not far:
            n=8 if r>.09 else (6 if r>.045 else 4)
            p.tube(a,tip,r,bark,n,h,False)
            if depth>=2 and abs(d.y)<.91 and not far:
                p.tube(a+up*r*.863,tip+up*h*.89,r*.657,'snow',5,h*.638,False)
            if depth==0 or (depth==1 and far):return
        else:return
        count=3 if depth>1 else 2
        vec=d.orthogonal().normalized();vn=d.cross(vec)
        phi=rr(0,tau)
        for j in range(count):
            ang=phi+j*2.3999
            spread=rr(.27,.79) if j!=0 else rr(.14,.41)
            dir=(d+spread*(vec*cos(ang)+vn*sin(ang))+up*rr(.06,.4)).normalized()
            base=tip if j==0 else a.lerp(tip,rr(.43,.95))
            rad=h*rr(.6,1.13)
            limb(base,dir,L*rr(.51,.91),rad,max(.004,rad*.55),depth-1)
    top=10.8 if k==1 else (3.95 if k==2 else 8.92)
    segments=11 if k!=2 else 7
    thick=.237 if k!=2 else .093
    a=V((0,-.17,0));dir=V((0,1,0))
    for i in range(segments):
        ratio=i/segments
        r=thick*(1-ratio)**.831
        d=V((rr(-.157,.157),1,rr(-.173,.173)))
        dir=dir.lerp(d,.68)
        b=a+dir*((top+.17)/segments)
        rad=thick*(1-(i+1)/segments)**.831+.011
        p.tube(a,b,r,bark,10 if not far else 6,rad,False)
        if i>=2 or k==2:
            ang=i*2.4+k*.52
            for j in range(2):
                angle=ang+rr(-.43,.48)+j*2.173
                loc=a.lerp(b,rr(.02,.91))
                direction=V((cos(angle),rr(.27,.91)+ratio*.45+(k==1)*.7,sin(angle))).normalized()
                length=rr(1.12,1.985)*(.38+.83*(1-ratio)**.38)
                if k==2:length*=.567
                limb(loc,direction,length,r*.455,r*.281,3 if k!=2 else 2)
        a=b
    if not far:
        for i in range(6):
            angle=tau*i/6
            p.tube((0,.56,0),(.41*cos(angle),-.082,.41*sin(angle)),thick*.57,bark,7,.076)
            p.orb((.25*cos(angle),.047,.25*sin(angle)),(.34,.146,.33),'snow',9,5)
    p.finish(where=(k*9,0,8 if far else 0))
for k in range(3):
    for far in [False,True]:
        random.seed(k+37615)
        grow(k,far)
p=Mesh('Brush')
for i in range(19):
    x,z=rr(-.98,.98),rr(-.39,.39);h=rr(.417,1.26)
    a=V((x,-.05,z));b=V((x+rr(-.29,.29),h*.67,z+rr(-.214,.214)))
    p.tube(a,b,.018,'bark',5,.011,False)
    for j in range(4):
        u=b.lerp(a,rr(0,.5))
        p.tube(u,(u.x+rr(-.39,.39),h+rr(-.12,.12),u.z+rr(-.223,.223)),.009,'bark',4,.002,False)
p.finish()
export('trees')
