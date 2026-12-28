"""Different late Soviet and nineties silhouettes. No branded badges."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
from transit import wheel
start(603)
black='metal/272727';chrom='metal/bec1bd';tire='metal/222326';glass='glass/3b4d5a';snow='snow'
def car(v,far=False):
    p=Mesh(('CarFar' if far else 'Car')+str(v))
    b=p.box;t=p.tube
    paint=['metal/7b2f29','metal/e4d7a9','metal/526662','metal/bfc8cb','metal/364e70','metal/926c42'][v]
    w=[.796,.814,.84,.875,.803,.799][v]
    wagon=v in [1,2];hatch=v in [3,4]
    chrome=chrom if v<3 else black
    length=[2.097,2.162,2.17,2.221,2.01,2.078][v]
    top=1.473 if wagon else 1.394
    front=.307 if v<3 else .18
    rear=-1.748 if wagon else (-1.246 if hatch else -1.081)
    fend=front+(.497 if not hatch else .773)
    back=rear-(.167 if wagon else .446)
    def slab(ys,zs,widths,m):
        a1,a2,a3,a4=ys
        z1,z2,z3,z4=zs
        x1,x2=widths
        pts=[(-x1,a1,z1),(x1,a1,z1),(x1,a2,z2),(-x1,a2,z2),(-x2,a3,z3),(x2,a3,z3),(x2,a4,z4),(-x2,a4,z4)]
        for ix,n in [([0,1,2,3],(0,-1,0)),([4,5,6,7],(0,1,0)),([0,1,5,4],(0,0,1)),([2,3,7,6],(0,0,-1)),([0,3,7,4],(-1,0,0)),([1,2,6,5],(1,0,0))]:
            p.face([pts[i] for i in ix],m,n)
    b((0,.516,0),(1.47,.289,3.75),tire,.087)
    b((0,.732,0),(2*w,.339,2*length),paint,.061)
    ramp=-.114 if hatch else -.046
    slab((.807,.807,.915+ramp,.926),(length-.016,-length+.017,length-.04,-length+.041),(w-.025,w-.061),paint)
    for s in [-1,1]:
        for a,c in [(length,1.635),(.914,-.933),(-1.619,-length)]:
            b((s*(w-.064),.472,(a+c)*.5),(.124,.364,abs(a-c)),'iron/'+paint[-6:],.027,fac=lambda p:.49+max(p.y-.27,0)*1.433)
        b((s*w,.463,.002),(.025,.044,1.832),chrome)
        for z in [-1.297,1.281]:
            b((s*(w-.161),.402,z),(.284,.216,.662),black,.042)
            if far:
                p.tube((s*(w-.151),.311,z),(s*(w+.016),.311,z),.319,tire,10)
                p.tube((s*w,.31,z),(s*(w+.024),.31,z),.187,chrom,9)
            else:
                p.set(rotation=rot(y=90))
                wheel(p,-z,.315,s*(w-.066),.315,.185,chrom,18)
                p.set()
                for i in range(10):
                    a=pi*i/10
                    a1=pi*(i+1)/10
                    t((s*w,.309+.369*sin(a),z+.369*cos(a)),(s*w,.309+.369*sin(a1),z+.369*cos(a1)),.021,paint,6,caps=False)
                b((s*(w-.041),.221,z-.344),(.171,.212,.039),tire,.017)
    # Windshield and rear window on the tapered passenger cabin.
    slab((.898,.898,top,top),(fend,back,front,rear),(w-.054,w-.17),glass)
    b((0,top+.006,(front+rear)*.5),((w-.16)*2,.067,front-rear+.105),paint,.031)
    for s in [-1,1]:
        for j,(x,z) in enumerate([(front,fend),(rear,back)]):
            t((s*(w-.167),top,x),(s*(w-.047),.89,z),.05,paint,7)
        for z in [-.384]+([-.991] if wagon else []):
            t((s*(w-.169),top,z),(s*(w-.042),.898,z-.014),.044,black,7)
        if not far:
            t((s*(w-.167),top,front),(s*(w-.167),top,rear),.026,chrome)
            t((s*(w-.052),.91,fend),(s*(w-.052),.91,back),.023,chrome)
            t((s*(w-.069),.936,fend-.056),(s*(w-.069),.936,back+.059),.018,snow)
            b((s*(w+.011),.692,-.051),(.023,.042,length*1.869),black,.009)
            for z in [-1.041,-.251]:
                b((s*(w+.028),.819,z),(.041,.042,.166),chrome,.017)
                b((s*(w+.019),.85,z),(.032,.021,.17),snow)
            for z in [-.394,.738,-1.193]:
                b((s*(w+.004),.726,z),(.009,.37,.012),black)
            t((s*(w-.103),1.004,.642),(s*(w+.096),1.017,.604),.026,black,7)
            b((s*(w+.101),1.025,.613),(.176,.113,.137),black,.028)
            b((s*(w+.101),1.085,.613),(.179,.027,.132),snow,.012)
            t((s*.694,.94,fend-.006),(s*.061,.999,fend-.074),.016,black,7)
        # Head and tail lamp lenses
        b((s*(w-.266),.686,length-.009),(.408,.205,.06),black,.019)
        b((s*(w-.273),.684,length+.017),(.306,.163,.038),'glass/e9e8bf',.014)
        b((s*(w-.073),.685,length+.017),(.074,.161,.038),'metal/f18027',.012)
        b((s*(w-.245),.694,-length-.006),(.389,.203,.037),'metal/8f2018',.016)
        b((s*(w-.136),.725,-length-.025),(.146,.12,.028),'metal/cc712a',.011)
        for side in [-1,1]:
            if s<0:continue
            b((0,.422,side*length),(w*2+.034,.158,.205),chrome,.057)
            b((0,.445,side*(length+.069)),(2*w-.01,.063,.103),black,.024)
            if not far:
                b((0,.498,side*(length+.131)),(.547,.161,.022),black,.01)
                p.quad((0,.501,side*(length+.146)),.529,.143,'plates',rectuv(0,0,4,8),rot(y=90-side*90))
    b((0,.702,length),(.682,.235,.057),black,.021)
    if not far:
        for i in range(5):b((0,.617+.042*i,length+.03),(.642,.009,.017),chrome)
        t((w-.312,.248,-length+.51),(w-.312,.248,-length-.138),.039,black,9)
        if wagon:
            for s in [-1,1]:
                t((s*.578,top+.144,front-.043),(s*.578,top+.144,rear),.018,black,7)
                for z in (front-.052,rear):t((s*.578,top,z),(s*.578,top+.147,z),.017,black,7)
    # Soft cloth of uneven snow over roof and bonnet. Windward patches on the glass.
    height=[.077,.088,.126,.041,.039,.103][v]
    b((0,top+.034+height*.4,(front+rear)*.5),(2*w-.281,height,front-rear+.132),snow,height*.42)
    le=length-fend
    b((0,.952+ramp*.316,fend+.5*le),(2*w-.183,.087,le+.035),snow,.036,rot(x=-ramp*32))
    if -back<length-.224:b((0,.966,(-length+back)*.5),(w*2-.169,.085,length+back),snow,.035)
    if not far:
        for k in range(16):
            htop=k>=7
            dx=random.uniform(-.52,.52)
            z=random.uniform(.06,.96)
            if htop:
                y=top+.034+height*.694
                z=rear+(front-rear)*z
            else:
                y=.96+ramp*.33+(z-.5)*ramp*.5
                z=fend+le*z
            p.orb((dx,y,z),(random.uniform(.17,.31),random.uniform(.05,.087),random.uniform(.188,.277)),snow,10,5,rot(y=random.randrange(180)))
        for t0 in range(7):
            dx=(t0-3)*.197
            p.orb((dx,.951+random.uniform(-.021,.026),fend+.036),(.225,.064,.104),snow,9,5)
        if v in (1,2,5):
            for side in [-1,1]:
                p.orb((side*(w-.172),1.172,(front+fend)*.5),(.142,.369,.074),snow,9,6,rot(x=-39))
    p.finish(where=(v*3,0,7 if far else 0))
for v in range(6):
    car(v);car(v,True)
export('motors')
