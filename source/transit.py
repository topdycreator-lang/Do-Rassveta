"""The last number 24. Longitudinal axis is +X."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(2413)
cream='metal/ffedbc';red='iron/aa3021';trim='metal/343231';rubber='metal/201e20';al='metal/bfbcb4';gold='metal/dbad4d';skin='metal/c9ac91'
def wheel(p,x,y,z,r,w,hub=al,n=24):
    s=-1 if z<0 else 1
    def disk(rr,d,l,m,bevel=0):
        p.tube((x,y,z+s*d),(x,y,z+s*(d+l)),rr,m,n,rr-bevel)
    disk(r,-w*.5,w*.869,rubber);disk(r,w*.35,.15*w,rubber,.032)
    disk(.86*r,w*.49,.017,'metal/302c2b',.014)
    disk(.64*r,w*.50,.025,hub)
    disk(.49*r,w*.50+.021,.015,'metal/514b42')
    disk(.26*r,w*.50+.028,.053,hub,.016)
    for j in range(8):
        a=tau*j/8
        p.tube((x+.377*r*cos(a),y+.377*r*sin(a),z+s*(.5*w+.035)),(x+.377*r*cos(a),y+.377*r*sin(a),z+s*(.5*w+.045)),.046*r,hub,6)
def bus():
    p=Mesh('Bus');B=p.box;T=p.tube
    # Floor and deep chassis.
    B((0,.79,0),(9.28,.27,2.36),trim,.067)
    B((0,1.023,0),(9.58,.248,2.398),cream,.047)
    B((0,1.23,0),(9.594,.223,2.42),red,.038)
    B((0,1.401,0),(9.61,.132,2.391),cream,.025)
    B((0,2.718,0),(9.57,.208,2.41),cream,.083)
    B((0,2.827,0),(9.46,.16,2.34),cream,.072)
    B((-.06,2.93,0),(9.32,.114,2.19),'snow',.048)
    for x in (-3.02,-.76,1.7):
        B((x,3.01,0),(1.09,.115,1.05),trim,.047)
        B((x,3.078,0),(1.094,.041,1.052),'snow',.02)
        B((x,2.599,0),(1.12,.051,.21),'lamp/fff2c9',.018)
    for s in (-1,1):
        z=1.159*s
        for x in [-2.714,2.766]:
            # The rolling assemblies are separate pivots. Solid axle, springs and hub support stay here.
            T((x,.489,0),(x,.489,.995*s),.113,trim,12)
            B((x,.602,s*.644),(1.321,.119,.162),rubber,.019)
            B((x,.51,s*.703),(.381,.182,.266),trim,.026)
            for i in range(10):
                a0=i*pi/10;a1=(i+1)*pi/10
                T((x+.56*cos(a0),.456+.56*sin(a0),1.195*s),(x+.56*cos(a1),.456+.56*sin(a1),1.195*s),.046,trim,6,caps=False)
            B((x-.59,.411,z-.11*s),(.051,.31,.31),rubber)
        for a,b in [(-4.73,-3.28),(-2.15,2.2),(3.34,4.74)]:
            B(((a+b)/2,.737,z),(b-a,.544,.1),cream,.033,fac=lambda v:.25+max(0,v.y-.44)*1.19)
            B(((a+b)/2,.532,z+.041*s),(b-a,.124,.032),red,.015)
            B(((a+b)/2,.485,z+.058*s),(b-a,.042,.04),trim,.014)
        for x in (-4.55,-3.44,1.96,3.55,4.397):
            B((x,.793,1.22*s),(.093,.049,.052),'glow/ff7a27',.01)
        for x in (-1.86,-.4,1.06):
            B((x+.544,.755,1.204*s),(1.389,.336,.03),'iron/a69279',.015)
            B((x+.544,.755,1.218*s),(1.358,.31,.027),'iron/d4ba97',.01)
            B((x+.544,.828,1.243*s),(.146,.027,.025),trim)
        for j in range(8):
            x=-4.112+j*1.175
            if s==-1 and j in (0,7):continue
            for side in (-1,1):B((x+side*.56,2.043,z),(.066,1.219,.134),cream,.019)
        # Full-width holes with rubber seals and a narrow top slider.
        for j in range(8):
            if s==-1 and j in (0,7):continue
            x=-4.112+j*1.175
            B((x,1.495,z+.072*s),(1.12,.057,.052),trim)
            for dx in (-.521,.521):
                B((x+dx,2.047,z+.076*s),(.054,1.095,.059),trim,.009)
            B((x,2.593,z+.077*s),(1.081,.042,.054),trim)
            B((x,2.314,z+.077*s),(1.081,.041,.054),trim)
            B((x+.05,2.46,z+.085*s),(.043,.29,.05),al)
            p.quad((x,2.045,z+.055*s),1.062,1.12,'fogged/9babc1',R=rot(y=180 if s<0 else 0))
            B((x+.485,2.028,z-.157*s),(.027,1.32,.035),gold)
            if s==1 or j not in [1,5]:
                B((x,1.352,.746*s),(.462,.1,.672),'metal/755747',.045)
                B((x-.201,1.616,.746*s),(.103,.589,.662),'metal/744e38',.034,rot(z=8))
                T((x-.204,1.915,.461*s),(x-.204,1.915,1.036*s),.028,al)
        T((-4.67,2.401,.392*s),(4.21,2.401,.392*s),.027,gold)
        B((0,2.673,s*1.219),(9.431,.039,.052),red,.013)
        B((0,2.708,s*1.209),(9.49,.021,.043),'snow')
        for x in (-4.693,4.693):B((x,2.018,z),(.15,1.291,.16),cream,.071)
        for x in (-4.735,4.735):
            B((x,2.082,s*.564),(.101,1.193,1.158),trim,.04)
            B((x+.045*(1 if x>0 else -1),2.083,s*.561),(.041,1.072,1.04),'glass/394855' if x>0 else 'glass/785944',.016)
        B((4.613,2.452,s*1.354),(.091,.063,.522),trim,.021)
        B((4.583,2.245,s*1.57),(.136,.356,.189),trim,.042)
        B((4.515,2.245,s*1.57),(.026,.331,.16),'glass',.01)
        p.line([(4.831,1.467,.431*s),(4.835,1.777,.684*s),(4.835,1.932,.58*s)],.014,trim)
        T((4.843,1.689,.897*s),(4.843,2.051,.339*s),.019,trim)
        for x in (s*4.71,):
            B((x,.808,0),(.21,.758,2.372),cream,.079)
            B((x+.145*(1 if x>0 else -1),.558,0),(.165,.194,2.446),trim,.068)
        for i in range(2):
            z=s*(.96-i*.254)
            T((4.81,.941,z),(4.858,.941,z),.118,trim,18)
            T((4.857,.941,z),(4.87,.941,z),.093,'lamp/fff0b8',18)
            B((-4.832,.813+.188*i,.959*s),(.063,.163,.261),'redlamp/ff3920' if i==0 else 'glow/ef6017',.027)
        B((-4.721,2.722,1.011*s),(.116,.091,.168),'redlamp/ff1b0b',.038)
    for i in range(7):B((4.821,.756+.052*i,0),(.044,.033,1.21),trim,.013)
    p.quad((4.824,2.505,0),1.637,.248,'lit_signs',signuv('bus'),rot(y=90))
    p.quad((-4.849,.858,0),.576,.153,'signs',signuv('plate'),rot(y=-90))
    p.quad((-4.833,1.225,0),1.755,.174,'signs',signuv('bus_back'),rot(y=-90))
    p.quad((-4.825,2.139,.676),.65,.316,'lit_signs',signuv('route'),rot(y=-90))
    p.quad((2.91,1.809,-1.255),.689,.32,'lit_signs',signuv('route'),rot(y=180))
    # Tail pipe with a proper bend, open dark bore, muffler and two bolted hangers.
    B((-3.731,.567,.683),(1.296,.331,.462),'iron/665c50',.102)
    T((-3.04,.584,.68),(-4.37,.584,.683),.131,'iron/554a40',18)
    p.line([(-4.139,.547,.684),(-4.314,.478,.7),(-4.432,.349,.714),(-4.523,.321,.72),(-4.888,.32,.72)],.047,'iron/4d4438',15,caps=False)
    T((-4.891,.32,.72),(-4.873,.32,.72),.0477,'iron/645f54',18,caps=False)
    T((-4.892,.32,.72),(-4.889,.32,.72),.039,'metal/110f0d',18)
    for x in [-4.443,-4.641]:
        B((x,.425,.719),(.038,.229,.024),trim,.005)
        T((x-.027,.32,.72),(x+.027,.32,.72),.055,trim,16)
    # Gasket around the number plate and the riveted enamel board. The route placard sits in clips on the glass.
    B((-4.826,.858,0),(.043,.194,.613),trim,.018)
    B((-4.81,1.225,0),(.041,.183,1.763),red,.008)
    B((-4.805,2.139,.676),(.038,.336,.681),trim,.012)
    for side in (-1,1):
        for h in (.774,.941):
            T((-4.844,h,.277*side),(-4.852,h,.277*side),.008,al,9)
        B((-4.803,.906,.959*side),(.041,.414,.318),trim,.018)
        for h in range(2):
            for bar in range(5):
                B((-4.864,.759+.189*h+bar*.027,.959*side),(.002,.003,.218),'iron/73351f')
        for h in [1.166,1.284]:
            T((-4.832,h,.832*side),(-4.84,h,.832*side),.009,al,8)
    for i in range(8):
        B((-4.815,1.669+i*.084,-.56),(.025,.003,.981),'iron/564339')
    B((-4.823,1.062,.0),(.022,.035,.317),trim,.006)
    # Right hand driving side. Flip the body longitudinally including winding but preserve readable plates.
    p.vertices=[(-x,y,z) for x,y,z in p.vertices]
    p.faces=[tuple(reversed(f)) for f in p.faces]
    start=0
    for f,slot in zip(p.faces,p.slots):
        end=start+len(f);uv=p.uvs[start:end][::-1]
        if list(p.mats)[slot] in ('signs','lit_signs'):
            su=max(q[0] for q in uv)+min(q[0] for q in uv)
            uv=[(su-t,h) for t,h in uv]
        p.uvs[start:end]=uv;p.tints[start:end]=p.tints[start:end][::-1];start=end
    p.finish()
    p=Mesh("BusTyre")
    wheel(p,0,0,0,.489,.331,'iron/cbb89d',28)
    for k in range(40):
        a=tau*k/40
        p.box((.484*cos(a),.484*sin(a),.011),(.009,.051,.267),'metal/1b1a1d',.003,rot(z=k*9))
    p.finish((2.714,.489,.969))
    p=Mesh('BusDoor');B=p.box
    B((0,1.495,0),(.566,2.107,.081),cream,.031)
    B((0,1.234,-.043),(.554,.222,.065),red)
    for y in (1.948,.875):
        B((0,y,-.051),(.438,.905 if y>1 else .379,.049),trim,.024)
        B((0,y,-.069),(.371,.831 if y>1 else .316,.035),'glass/4d5b5f',.015)
    B((-.268,1.501,-.045),(.024,2.103,.051),rubber)
    p.finish()
if __name__=='__main__':
    bus();export('transit')
