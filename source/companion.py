"""Муха. Sculpted tricolour yard dog. The poll, jaw, thighs, hocks, paws and tail have separate pivots."""
from forge import *
from math import exp,atan2
brown='fur/b57043'
black='fur/312821'
gold='fur/ae6d3d'
white='fur/f7eed9'
felt='leather/381d14'
nose='skin/231d1c'
brass='metal/b6904c'
r=random.uniform
def sat(a):return min(1.,max(0.,a))
def interp(v,a,b):
    v=sat(v)
    return tuple(i*(1-v)+v*j for i,j in zip(a,b))
def lerp4(c,d,t):
    return (*interp(t,c[:3],d[:3]),1.)
def color(k):return (*parse(k)[1],1.)
def pigmentation(p,start,mode):
    # The stripe is painted into the vertex layer so the coat stays continuous around joints.
    br=color(brown); light=color(white); dark=color(black)
    chin=color('fur/e6d9bb')
    tip=color('fur/cc955d')
    for i in range(start,len(p.vertices)):
        x,z,y=p.vertices[i]; z=-z
        f=.49*sin(147.*z+23.*x)+.227*cos(165.*y+21.*x)+.261*sin(x*98+y*33.)
        if mode=='head':
            eye=exp(-((abs(x)-.051)/.039)**2-((y-.039)/.035)**2)
            blend=.36*sat(2.*abs(x)*7.4)+.397*sat(y*10.)
            base=lerp4(br,dark,blend+.066*f+eye*.39)
            base=lerp4(base,tip,.70*exp(-((abs(x)-.056)/.024)**2-((y-.073)/.015)**2))
            stripe=sat((.013+.033*sat((z-.092)*13.)-abs(x+.0025*sin(y*60.)+.0032)+.003*f)*154.)*sat((.095-y)*32.)
            whisker=sat((z-.105+.004*f)*29.)*sat((.013-y)*61.)
            bib=sat((-y-.041-.19*(abs(x)-.054)+.005*f)*51.)
            base=lerp4(base,chin,max(stripe,whisker,bib))
            base=lerp4(base,dark,sat((z-.197)*31.))
        elif mode=='leg':
            h=sat((y+.039)*8.)
            base=lerp4(br,dark,.31*h+.037*f)
            base=lerp4(base,light,sat((-y-.103+.02*sin(59*x+47*z)+.011*f)*30.))
        else:
            saddle=sat((y-.381+.041*sin(z*17)+.055*cos(12*z)+.018*f)*19.)*sat((.163-abs(z+.032))*19.)
            base=lerp4(br,dark,.9*saddle+.062*f+.066)
            bib=sat((z-.229-.46*(y-.52)+.013*f)*28.)
            belly=sat((.245-y+.013*f)*41.)
            collar=sat((.025-abs(z+.44*(y-.423)-.219)+.006*f)*52.)
            base=lerp4(base,light,max(bib,collar,belly))
        p.tints[i]=tuple(sat(c*(.953+.067*f)) for c in base[:3])+(1.,)

def loft(p,rows,n,mode,detail=2):
    # Catmull-Rom along the spine. Cross sections successively run toward the nose.
    k0=len(p.vertices)
    seams=[];length=0.
    for j in range((len(rows)-1)*detail+1):
        k=min(j//detail,len(rows)-2)
        a,b,c,d=rows[max(k-1,0)],rows[k],rows[k+1],rows[min(k+2,len(rows)-1)]
        t=(j/detail)-k
        z,y,w,h=[.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t) for a,b,c,d in zip(a,b,c,d)]
        curve=[]
        for i in range(n):
            angle=-i*tau/n
            q=min(h,w)*(.014*cos(angle*8.+5.*z)+.013*sin(angle*11.+23.*z))
            x=(w+q)*cos(angle)
            yy=(h+q)*sin(angle)+y
            zz=z
            if mode=='head':
                eye=exp(-((abs(x)-.052)/.027)**2-((yy-.044)/.025)**2)*sat((z-.034)*37.)
                zz-=.0126*eye
                zz+=.005*exp(-((yy-.063)/.013)**2-((abs(x)-.057)/.023)**2)
                yy-=.009*sat((zz-.121)*14.)*sat((.024-yy)*37.)
            curve.append(V((x,yy,zz)))
        if seams:
            prev=seams[-1]
            step=sum((p1-p0).length for p1,p0 in zip(curve,prev))/len(curve)
            for i in range(n):
                b1=(i+1)%n
                u=i/n*1.596;u1=(i+1)/n*1.596;v=length*2.7;v1=(length+step)*2.7
                p.face([prev[i],curve[i],curve[b1],prev[b1]],'fur',uv=[(u,v),(u,v1),(u1,v1),(u1,v)],smooth=True)
            length+=step
        seams.append(curve)
    p.face(seams[0],'fur',(0,0,-1))
    p.face(seams[-1],'fur',(0,0,1))
    pigmentation(p,k0,mode)
    return seams

def make():
    p=Mesh('Mouha')
    body=loft(p,[(-.297,.408,.013,.018),(-.273,.393,.072,.089),(-.226,.387,.109,.133),
      (-.175,.374,.121,.149),(-.101,.376,.112,.14),(-.031,.368,.123,.156),
      (.041,.364,.127,.164),(.121,.379,.131,.171),(.179,.401,.126,.163),
      (.218,.447,.113,.154),(.245,.461,.097,.129),(.281,.477,.076,.084),(.302,.482,.044,.059),(.319,.48,.009,.012)],38,'coat')
    # Worn leather collar and a stamped brass disk.
    p.lathe((0,.499,.206),[(-.019,.111,.109),(-.015,.116,.115),(.014,.116,.115),(.018,.111,.109)],'leather/99362a',34,rot(x=35))
    p.lathe((0,.502,.207),[(.006,.117,.116),(.01,.117,.116)],'leather/d39469',34,rot(x=35),caps=False)
    p.line([(.0,.449,.294),(.004,.418,.319),(.003,.394,.326)],.0046,brass,7)
    p.tube((0,.394,.32),(0,.394,.327),.017,brass,17)
    p.tube((0,.394,.327),(0,.394,.328),.011,'metal/876743',17)
    p.finish((5.64,0,0))
    p=Mesh("Muzzle")
    loft(p,[(-.092,.022,.011,.033),(-.066,.022,.074,.081),(-.024,.025,.096,.096),
            (.021,.025,.109,.101),(.053,.025,.108,.096),(.085,.021,.097,.084),
            (.102,.014,.078,.073),(.124,-.001,.062,.054),(.157,-.003,.053,.041),
            (.192,-.003,.047,.034),(.213,.004,.034,.027),(.223,.011,.023,.014)],44,"head",3)
    p.orb((0,.015,.219),(.033,.023,.021),nose,20,10)
    p.line([(0,.001,.236),(.0,-.013,.231),(.0,-.022,.219)],.0024,nose,6)
    for sg in (-1,1):
        p.orb((.017*sg,.017,.234),(.009,.005,.005),'leather/151311',12,6,rot(z=sg*24))
        # Almond rim, brown iris, pupil, catchlight, brow.
        p.orb((.053*sg,.044,.095),(.021,.017,.012),'skin/221d19',18,10,rot(y=sg*20,z=-sg*7))
        p.orb((.054*sg,.046,.102),(.0143,.013,.009),'skin/5c3821',17,8,rot(y=sg*22))
        p.orb((.054*sg,.046,.108),(.009,.009,.004),'leather/150f0b',13,8)
        p.orb((.054*sg-.003,.052,.111),(.0024,.0022,.0014),'glow/aaa697',8,4)
        p.line([(.033*sg,.048,.103),(.045*sg,.06,.104),(.056*sg,.062,.1),(.065*sg,.06,.099),(.075*sg,.047,.084)],.0028,'fur/382822',6)
        for j in range(10):
            z=.142+r(.0,.058);x=sg*(.056-.40*(z-.142))
            y=r(-.023,-.01)
            p.orb((x,y,z),(.002,.002,.003),'fur/412f29',6,3)
            if j%2==0:p.line([(x*.92,y,z),(x*1.47,y+.004,z+.012),(x*1.76,y-.003,z+.009)],.00062,'fur/b49979',4)
        p.line([(.032*sg,-.026,.212),(.041*sg,-.036,.19),(.052*sg,-.043,.152),(.061*sg,-.046,.127),(.067*sg,-.036,.111)],.0037,'skin/40201c',7)
        # Hanging triangular ears with a soft ridge and rolled edge.
        p.lathe((sg*.09,.081,.013),[(-.161,.006,.009,sg*.041,.016),(-.15,.011,.023,sg*.049,.013),(-.122,.016,.045,sg*.048,.011),(-.076,.023,.053,sg*.045,.003),(-.043,.031,.062,sg*.042,.003),(-.021,.034,.059,sg*.031,.004),(.006,.036,.05,sg*.021,.003),(.019,.032,.037,sg*.01,.001),(.024,.012,.014)],'fur/492e1d',22,rot(x=(-2 if sg>0 else 4),z=5*sg))
    p.finish((5.64,.538,.226))
    p=Mesh("DogJaw")
    p.orb((0,-.016,.031),(.047,.022,.071),'fur/e9d9ba',19,9,rot(x=2))
    p.orb((0,-.003,.029),(.05,.014,.073),'skin/381817',18,8)
    p.orb((0,.003,.065),(.027,.011,.04),'skin/c67168',16,8,rot(x=8))
    p.finish((5.64,.495,.338))
    for k in range(2):
        p=Mesh(('Haunch','ForeLeg')[k])
        thigh=[(-.213,.029,.03,0,.026),(-.179,.036,.045,0,.047),(-.133,.046,.066,0,.038),
               (-.075,.061,.084,0,.018),(-.023,.065,.092),(.019,.064,.084),(.065,.049,.061),(.084,.023,.026)]
        arm=[(-.212,.023,.028,0,-.026),(-.174,.036,.048,0,-.028),(-.125,.039,.049,0,-.019),
             (-.078,.047,.051,0,-.007),(-.041,.051,.056),(.015,.056,.063),(.067,.041,.045),(.094,.021,.02)]
        p.lathe((0,0,0),arm if k else thigh,'fur',20)
        pigmentation(p,0,'leg')
        p.finish((5.727,.397,.169 if k else -.196))
        p=Mesh(("Hock","Wrist")[k])
        hock=[(-.178,.017,.022,0,-.053),(-.151,.02,.025,0,-.043),(-.122,.019,.022,0,-.052),(-.094,.019,.022,0,-.054),
            (-.079,.024,.026,0,-.055),(-.051,.028,.031,0,-.042),(-.03,.026,.032,0,-.022),(.0,.031,.037),(.03,.022,.023)]
        wrist=[(-.177,.018,.021,0,.025),(-.148,.021,.02,0,.021),(-.124,.0165,.021,0,.016),(-.095,.019,.022,0,.013),(-.046,.024,.027,0,.004),(-.023,.023,.03,0,.0),(.002,.029,.033),(.036,.024,.023)]
        p.lathe((0,0,0),wrist if k else hock,white,16)
        p.finish((5.727,.212,.143 if k else -.166))
    p=Mesh("Paw")
    p.orb((0,-.006,.01),(.032,.026,.041),white,16,8)
    for j in range(4):
        z=.032+.013*(1.-abs(j-1.5)*.8)
        p.orb(((j-1.5)*.015,-.017,z),(.0098,.0134,.017),white,10,6)
        p.orb(((j-1.5)*.015,-.022,z+.011),(.005,.007,.011),felt,8,4)
    p.finish((5.727,.033,.168))
    p=Mesh("Tail")
    rows=[(-.196,.244,.004),(-.168,.228,.018),(-.137,.202,.028),(-.114,.166,.037),(-.109,.121,.043),(-.093,.079,.047),(-.078,.041,.043),(-.049,.011,.041),(-.026,.003,.036),(.026,0,.022)]
    p.lathe((0,0,0),[(a,c,c*.94,0,b) for a,b,c in rows],gold,14,rot(x=180))
    for i,(x,z,y) in enumerate(p.vertices):
        t=sat((y-.082+.012*cos(x*114.)+.019*sin(z*41.))*17.)
        p.tints[i]=lerp4(color('fur/804026'),color(white),t)
    p.finish((5.64,.426,-.23))

