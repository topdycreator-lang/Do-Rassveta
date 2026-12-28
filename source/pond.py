"""Equipment left at the hockey box. Curved laminated blade, puck, and empty
food tins with rolled seams. Mesh coordinates are the local animation pivots."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(1998)
pine="wood/e4c18e";stick="wood/893c27";steel="metal/b9b6aa";soot="leather/222228"
wrap="cloth/f8e7c7"
# Origin is the centre of contact on the taped blade. Its face looks north (-Z).
p=Mesh("RinkStick")
def sweep(s):
    return .012+.026*s**2-.024*s
sections=[(-.187,.012,.075),(-.178,.004,.09),(-.153,.002,.095),(-.097,.0,.094),(-.033,.0,.09),(.052,.0,.084),(.127,.002,.082),(.171,.009,.094),(.193,.02,.128),(.207,.054,.143)]
def blade_section(x,h0,h1,extra=0.):
    z=sweep((.2-x)/.4)
    return [V((x,h+o,z+d)) for h,o,d in [(h0,-extra,-.006-extra),(h0,-extra,.006+extra),(h0+.003,0,.009+extra),(h1-.003,0,.009+extra),(h1,extra,.006+extra),(h1,extra,-.006-extra),(h1-.003,0,-.009-extra),(h0+.003,0,-.009-extra)]]
for j,(a,b) in enumerate(zip(sections,sections[1:])):
    ringa=blade_section(*a);ringb=blade_section(*b)
    for k in range(8):
        l=(k+1)%8
        pts=[ringa[k],ringa[l],ringb[l],ringb[k]]
        p.face(pts,pine if k in [0,4] else soot if j<6 else stick,(0,(-1 if k==0 else 1 if k==4 else 0),-1 if k>4 else 1))
    if not j:p.face(ringa,pine,(-1,0,0))
for i in range(11):
    x=-.161+i*.019
    z=sweep((.2-x)/.4)
    p.box((x,.047,z),(.0188,.094-.001*i,.024),soot if i%3 else "leather/2e2e2d",.002,rot(y=-i*.72,z=-3))
origin=V((.188,.076,.013))
tip=V((.634,1.203,1.006))
axis=(tip-origin).normalized()
u=axis.cross(V((0,0,1))).normalized()
r=Matrix((u,axis,u.cross(axis))).transposed()
length=(tip-origin).length
def grip(a,b,w,h,m):
    p.box(origin+axis*((a+b)/2),(w,b-a,h),m,.004,r)
grip(.0,length,.033,.026,pine)
grip(.03,.125,.034,.027,stick)
grip(.133,.184,.034,.027,soot)
for i in range(5):grip(.27+i*.019,.28+i*.019,.034,.027,stick)
grip(.37,.648,.034,.027,'iron/2f6969')
for s in [-1,1]:
    p.box(origin+axis*.509+r@V((s*.017,0,.0)),(.002,.243,.005),wrap,.0005,r)
for k in range(2):
    end=length-.006 if not k else .959
    for i in range(11):
        grip(end-.019*(i+1),end+.001-.019*i,.037,.03,wrap if i%3 else 'cloth/d6ccb4')
grip(length-.016,length+.002,.047,.034,soot)
p.finish(where=(0,0,0))
p=Mesh("RubberPuck")
p.lathe((0,0,0),[(-.013,.035),(-.011,.0384),(.011,.0384),(.013,.035)],soot,28)
for t in range(41):
    a=tau*t/41
    p.box((.038*sin(a),0,.038*cos(a)),(.003,.019,.0012),"leather/383635",R=rot(y=math.degrees(a),z=18))
p.tube((0,.012,0),(0,.0134,0),.032,"leather/2a2827",23)
p.box((0,.0135,0),(.046,.0008,.005),'metal/c6946a',R=rot(y=43))
p.finish(where=(-.041,.014,-.081))
for i,n in enumerate([19,22,23]):
    p=Mesh("Tin"+str(i))
    h=.208; rad=.083
    # Open rolled top with an actual inner wall, bases with two stamped rings.
    p.lathe((0,0,0),[(0.,.079),(.003,.086),(.008,.086),(.011,rad),(h-.011,rad),(h-.008,.087),(h-.002,.087),(h,.084),(h,.079),(h-.013,.079),(.015,.079)],steel,28)
    p.tube((0,.014,0),(0,.017,0),.0785,"metal/605955",26)
    for k in range(3):p.tube((0,.018+k*.038,0),(0,.022+k*.038,0),rad+.001,steel,28)
    su,sv,w,hg=rectuv(n%8,n//8,8,8)
    for j in range(26):
        a=tau*j/26-pi*.5
        b=tau*(j+1)/26-pi*.5
        r=rad+.0022
        v=1.-sv
        u0=su+w*((j%13)/13.)
        u1=su+w*((j%13+1)/13.)
        p.face([(r*sin(a),.019,r*cos(a)),(r*sin(b),.019,r*cos(b)),(r*sin(b),.194,r*cos(b)),(r*sin(a),.194,r*cos(a))],"labels",(sin((a+b)*.5),0,cos((a+b)*.5)),[(u0,v-hg),(u1,v-hg),(u1,v),(u0,v)],smooth=True)
    p.finish(where=(-.8+.8*i,.0,-1.73))
export("pond")

