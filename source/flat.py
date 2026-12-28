"""The fifth-floor one-room apartment. XZ plan uses the entrance centre as origin."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
import fixtures
start(19653)
r=random.uniform
oak='wood/c39877'; walnut='wood/7c553c'; pine='wood/8b6843'; steel='metal/aba594';nickel='metal/cccbbe'
ivory='metal/e1d8bf';gold='metal/d7a34e'; black='metal/262323'; tea='glass/512410'
linen='cloth/eee1c7'; flower='fabric';maroon='cloth/95482d';shadow='wood/402b28'; porcelain='metal/f5e4c7'
def paper(p,n,c,w,h,a=0,m='blocks',roll=0):
    p.quad(c,w,h,m,rectuv(n%8,n//8,8,8),rot(y=a,z=roll))
def trim(p,x,z,w,d=0.13,paint='wallpaper'):
    p.box((x,1.424,z),(w,2.827,d),paint)
    p.box((x,.086,z),(w,.106,d+.042),walnut,.011)
    p.box((x,2.708,z),(w,.094,d+.052),'render',.019)
def curtains(p,x,w,n,bottom):
    T=p.tube;B=p.box
    T((x-w*.86,2.568,-.456),(x+w*.86,2.568,-.456),.027,walnut)
    for s in [-1,1]:
        a=x+s*w*.772
        p.orb((x+w*.876*s,2.567,-.456),(.077,.056,.056),gold)
        T((a,2.569,-.231),(a,2.569,-.45),.022,steel)
        for i in range(6):
            u=x+s*w*(.405+.0532*i)
            T((u,2.485,-.457),(u,2.585,-.457),.017,gold,7)
        for j in range(27):
            q=j/26
            last=None
            for a in range(9):
                t=a/8
                u=x+s*w*(.36+.345*q+.118*sin(t*pi)*(.91-q))
                z=-.46+.084*cos(35*q+.62*sin(t*4))-.094*t
                y=2.493-t*(2.5-bottom+.046*sin(q*25))
                now=(u,y,z)
                if j:
                    if a:
                        tex='fabric/eedbb9' if n else 'cloth/d8a17f'
                        p.face([pr[a-1],last,now,pr[a]],tex,(0,0,-1),[(q-.038,1-t+.125),(q,1-t+.125),(q,1-t),(q-.038,1-t)],smooth=True)
                        p.face([pr[a-1],last,now,pr[a]],tex,(0,0,1),smooth=True)
                if a==0:nxt=[]
                nxt.append(now);last=now
            pr=nxt
    fixtures.radiator(p,x,.471,-.394,13,.092,1 if n else -1)
    # Two short catches sit on the frame instead of hanging off the glass.
    for side in [-1,1]:
        a=x+side*w*.165
        B((a,1.515,-.183),(.031,.153,.024),steel,.008)
        T((a,1.558,-.184),(a,1.558,-.226),.011,nickel,9)
        T((a,1.558,-.226),(a+.069*side,1.491,-.226),.012,ivory,9)
def ceiling(p,x,z,cable=.47,k=0):
    c=(x,2.721-cable,z)
    p.tube((x,2.755,z),c,.009,black,6)
    p.lathe((x,2.671,z),[(0,.055),(.078,.1),(.091,.1)],walnut,16)
    p.lathe(c,[(0,.061),(.086,.061),(.091,.054)],steel)
    if k==0:
        p.lathe(c,[(-.178,.252),(-.144,.251),(-.119,.208),(-.016,.124),(.038,.062)],'cloth/f39148',28)
    else:
        p.lathe(c,[(-.228,.11),(-.167,.211),(-.042,.186),(.021,.089)],'glass/d0a165',24)
    p.orb((x,c[1]-.172,z),(.115,.103,.115),'bulb/ffdc97',16,8)
def living_shell():
    p=Mesh('FlatShell')
    B=p.box;T=p.tube
    B((-2.418,-.06,-2.976),(7.112,.191,5.714),'boards')
    B((-.61,.037,-2.036),(3.395,.011,3.462),'tile')
    B((-2.404,2.829,-2.93),(7.116,.171,5.811),'render')
    for x,z,w in [(-3.618,-5.692,4.736),(.486,-5.692,1.236),(.486,-3.713,1.24),(-1.948,-3.713,.86)]:
        trim(p,x,z,w)
    for x,z in [(-.711,-5.71),(-.803,-3.713)]:
        B((x,2.487,z),(1.416,.58,.145),'wallpaper')
        for k in [-1,1]:B((x+k*(.58 if z< -5 else .67),1.145,z),(.095,2.262,.192),walnut,.011)
        B((x,2.206,z),(1.36,.107,.197),walnut,.01)
    for x,z,d in [(-5.949,-2.983,5.586),(1.093,-2.982,5.58),(-2.369,-2.069,3.673),(-2.369,-5.456,.55)]:
        p.set((x,0,z),rot(y=90))
        trim(p,0,0,d)
    p.set((-2.369,0,-4.543),rot(y=90))
    B((0,2.475,0),(1.348,.61,.159),'wallpaper')
    B((0,2.191,0),(1.362,.103,.214),walnut,.016)
    for k in [-1,1]:B((k*.653,1.14,0),(.096,2.239,.2),walnut,.014)
    p.set()
    # Interior window reveals around the actual openings in the exterior shell.
    for a,b in [(-5.956,-5.135),(-3.245,-1.613),(.17,1.094)]:
        trim(p,(a+b)*.5,-.256,b-a,.074)
    for n,(x,w) in enumerate([(-4.19,1.89),(-.721,1.782)]):
        B((x,2.597,-.257),(w,.389,.067),'wallpaper')
        B((x,2.708,-.256),(w,.094,.126),'render',.019)
        B((x,.086,-.256),(w,.106,.116),walnut,.011)
        B((x,.471,-.254),(w,.923,.07),'wallpaper')
        B((x,.89,-.323),(w+.114,.063,.424),'enamel',.014)
        for s in [-1,1]:B((x+s*w*.5,1.673,-.204),(.041,1.54,.185),'enamel')
        curtains(p,x,w,n,.165 if n==0 else 1.001)
    ceiling(p,-.717,-1.969,.331)
    ceiling(p,-4.091,-2.764,.495,1)
    B((-.677,2.694,-4.719),(.382,.146,.382),'bulb/ffd8a1',.064)
    B((-1.639,1.365,-5.602),(.141,.166,.057),ivory,.018)
    B((-1.639,1.365,-5.564),(.111,.141,.028),black,.011)
    B((.944,1.701,-4.733),(.082,.736,1.367),walnut,.011)
    for z in [-5.229,-4.929,-4.582,-4.206]:
        T((.944,1.994,z),(.794,1.986,z),.013,nickel)
        T((.792,1.99,z),(.793,2.044,z),.014,nickel)
    # Wool coat on the peg, neck loop and sleeves.
    p.lathe((.74,0,-5.164),[(.617,.115,.247),(.931,.124,.25),(1.471,.113,.216),(1.858,.116,.224),(1.959,.085,.117)],'cloth/5d4840',16)
    for k in [-1,1]:
        T((.71,1.803,-5.169+k*.2),(.619,1.104,-5.145+k*.246),.098,'cloth/4e4244',10,.068)
    for h in [1.181,1.394,1.569]:p.orb((.612,h,-5.133),(.016,.022,.022),black)
    for k in [-1,1]:
        p.orb((.582,.118,-4.403+.102*k),(.168,.079,.083),'cloth/856b52')
        T((.684,.117,-4.405+.102*k),(.684,.341,-4.405+.102*k),.081,'cloth/614839',10,.075)
    B((-.722,.042,-5.171),(1.095,.019,.676),'cloth/605140',.006)
    p.quad((-.722,.052,-5.171),1.088,.671,'rush',R=rot(x=-90))
    p.finish(where=(0,0,0))
    p=Mesh('Rocker')
    p.box((0,0,0),(.094,.111,.032),ivory,.013)
    p.finish(where=(-1.639,1.365,-5.541))
def legs(p,x,y,z,w,d,c=walnut):
    for k in [-1,1]:
        for j in [-1,1]:
            p.box((x+w*k*.432,y*.5+.035,z+d*j*.42),(.052,y,.056),c,.008)
def cabinet(p,x,z,w,d,h,body=oak,doors=walnut,facing=0,y=.089):
    p.set((x,y,z),rot(y=facing))
    B=p.box
    B((0,h*.5,0),(w,h,d),body,.018)
    B((0,h+.014,0),(w+.032,.044,d+.026),doors,.01)
    for k in [-1,1]:
        B((k*w*.246,h*.514,d*.5+.016),(w*.482,h*.912,.044),doors,.016)
        B((k*.058,h*.673,d*.5+.049),(.028,.142,.036),steel,.011)
        if y<.5:
            for j in [-1,1]:B((k*(w*.5-.053),-.033,j*(d*.5-.054)),(.065,.1,.065),body,.006)
    p.set()
def stove():
    p=Mesh("Cooking")
    B=p.box;T=p.tube
    for z in [-2.235,-1.255]:
        cabinet(p,.718,z,.95,.528,.76,'metal/d1ccc0','metal/bbb48a',-90)
        cabinet(p,.852,z,.95,.355,.668,'enamel/e2dbc3','enamel/dacd9f',-90,1.489)
        for k in [-1,1]:
            B((.991,1.455,z+.317*k),(.087,.156,.054),steel,.006)
    B((.996,1.226,-1.748),(.039,.686,2.276),'ceramic')
    fixtures.sink(p)
    B((.697,.986,-2.377),(.595,.116,.629),ivory,.016)
    for x in [.56,.827]:
        for z in [-2.244,-2.528]:
            T((x,1.043,z),(x,1.068,z),.109,darksteel,14)
            T((x,1.067,z),(x,1.077,z),.059,black,13)
    for i in range(4):
        z=-2.165-i*.124
        T((.413,.986,z),(.37,.986,z),.031,black,8)
    B((.663,.919,-3.191),(.674,1.708,.712),'enamel/d8d5c1',.048)
    for x in [.436,.883]:
        for z in [-3.44,-2.939]:
            T((x,.036,z),(x,.086,z),.041,black,10)
    for y,h in [(.71,1.21),(1.562,.424)]:B((.339,y,-3.183),(.112,h,.676),'enamel/e8e6d9',.047)
    p.line([(.311,1.144,-2.941),(.232,1.15,-2.941),(.232,.787,-2.941),(.31,.788,-2.941)],.018,steel)
    paper(p,46,(.278,1.558,-3.198),.251,.262,-90)
    paper(p,52,(.277,.932,-3.236),.227,.211,-90,roll=-6)
    p.orb((.272,1.019,-3.239),(.013,.029,.031),'metal/cc4531')
    # Stacked enamel saucepans, spice tins and spoon on the counter.
    for i in range(3):
        y=1.079+.039*i
        p.lathe((.817,y,-2.53),[(0,.094),(.068,.118),(.08,.118)],'metal/96b8af',18)
    for i in range(4):
        x=.874;z=-1.26-i*.177
        T((x,.928,z),(x,1.08,z),.062,['metal/e1c195','metal/c65a49','metal/a5593a','metal/88a49e'][i],13)
        T((x,1.075,z),(x,1.093,z),.066,steel,13)
    B((.967,1.23,-1.822),(.034,.111,.083),ivory,.007)
    p.finish(where=(0,0,0))
    p=Mesh("Kettle")
    body='metal/c3d6d5';rim='metal/4d5c62'
    bakelite='metal/282222'
    # UV seam is aligned with the back of the spout and the botanical print
    # follows the body continuously on both sides.
    rows=[(.011,.096),(.013,.113),(.017,.124),(.025,.132),(.039,.137),(.064,.139),(.109,.139),(.141,.136),(.159,.131),(.174,.123),(.188,.112),(.197,.099),(.201,.087),(.206,.087)]
    sides=48
    def point(a,y,r):return (sin(a*tau)*r,y,-cos(a*tau)*r)
    for (a,r1),(b,r2) in zip(rows,rows[1:]):
        for i in range(sides):
            u,v=i/sides,(i+1)/sides
            p.face([point(u,a,r1),point(u,b,r2),point(v,b,r2),point(v,a,r1)],'rowan',uv=[(u,a/.213),(u,b/.213),(v,b/.213),(v,a/.213)],smooth=True)
    p.lathe((0,0,0),[(.01,.108),(.012,.116),(.014,.116)],rim,36)
    p.lathe((0,0,0),[(.201,.087),(.203,.09),(.207,.091),(.208,.089)],rim,36)
    p.lathe((0,0,0),[(.206,.089),(.208,.092),(.213,.091),(.214,.083),(.222,.074),(.228,.052),(.229,.017)],body,36)
    p.lathe((0,0,0),[(.227,.021),(.23,.023),(.234,.015),(.243,.017),(.247,.029),(.257,.029),(.262,.022),(.264,.014)],bakelite,21)
    p.tube((0,.263,0),(0,.265,0),.006,nickel,10)
    p.box((0,.265,0),(.009,.001,.001),darksteel)
    p.tube((.036,.227,.058),(.036,.23,.058),.003,black,8)
    # A hollow rolled lip, gently rising neck and an inset dark bore.
    rings=[]
    for y,z,r,tilt in [(.082,.109,.047,.911),(.099,.136,.041,.927),(.118,.157,.034,.777),(.142,.179,.027,.689),(.168,.198,.021,.542),(.196,.213,.019,.459),(.208,.218,.019,.347),(.209,.218,.016,.347),(.18,.206,.014,.504),(.155,.19,.012,.583)]:
        row=[]
        for i in range(24):
            a=i*tau/24
            row.append(V((r*cos(a),y-r*sin(a)*sin(tilt),z+r*sin(a)*cos(tilt))))
        rings.append(row)
    for j in range(len(rings)-1):p.bridge(rings[j:j+2],body if j<5 else rim if j<7 else black,smooth=True)
    p.face(rings[-1],black,(0,1,.42))
    for k in [-1,1]:
        p.tube((k*.121,.153,0),(k*.144,.153,0),.025,rim,15)
        p.tube((k*.137,.153,0),(k*.151,.153,0),.016,nickel,15)
        p.tube((k*.149,.153,0),(k*.155,.153,0),.008,black,8)
    arch=[(-.144,.158,0),(-.147,.208,0),(-.144,.249,0),(-.136,.281,0),(-.124,.303,0),(-.108,.322,0),(-.081,.341,0),(-.057,.349,0),(.057,.349,0),(.081,.341,0),(.108,.322,0),(.124,.303,0),(.136,.281,0),(.144,.249,0),(.147,.208,0),(.144,.158,0)]
    p.line(arch,.008,nickel,12)
    p.lathe((0,.349,0),[(-.089,.013,.013,0,0),(-.082,.021,.021,-.004,0),(-.069,.023,.023,-.001,0),(-.052,.019),(.052,.019),(.069,.023,.023,-.001,0),(.082,.021,.021,-.004,0),(.089,.013)],bakelite,20,rot(z=-90))
    p.finish(where=(.554,1.067,-2.244))
darksteel="metal/525353"


def cup(p,x,y,z):
    p.lathe((x,y,z),[(0,.053),(.008,.089),(.014,.094),(.019,.084),(.013,.063)],porcelain,18)
    p.lathe((x,y+.013,z),[(0,.038),(.009,.043),(.085,.053),(.092,.052),(.093,.048),(.016,.04)],porcelain,25)
    for h in [.027,.082]:
        p.lathe((x,y+h,z),[(0,.044 if h<.03 else .0535),(.006,.045 if h<.03 else .054)],'metal/577ba6',25,caps=False)
    p.line([(x+.049+.032*sin(pi*i/13),y+.068+.031*cos(pi*i/13),z) for i in range(14)],.0065,porcelain,7)
def mandarin(p,a):
    x,y,z=a
    p.orb((x,y,z),(.048,.042,.049),'render/ff8425',15,8)
    p.orb((x,y+.04,z),(.014,.005,.012),'metal/62713b',8,4)
    p.tube((x,y+.038,z),(x+.006,y+.048,z),.003,pine,6)
def plant(p,x,y,z,width=.11):
    h=width*1.61
    p.lathe((x,y,z),[(0,width*.667),(.86*h,width),(.88*h,width*1.07),(h,width*1.1)],'render/af5d3c',14)
    p.tube((x,y+h,z),(x,y+h+.006,z),width*.943,'aged/482b22',13)
    for k in range(13):
        a=k*2.399
        f=r(.94,2.1)*width
        v=V((cos(a),0,sin(a)))
        q=V((x,y+h,z))+v*r(0,.027)
        e=q+v*f+V((0,r(.054,.31),0))
        u=q.lerp(e,.67)+V((0,.07,0))
        p.line([q,u,e],.005,'cloth/34442b',5)
        wing=V((-v.z,0,v.x))*.038
        p.face([q,u-wing,e,u+V((0,.019,0))],'cloth/516834',(0,1,0))
        p.face([q,u+V((0,.019,0)),e,u+wing],'cloth/4d7446',(0,1,0))
        p.face([q,u-wing,e,u+wing],'cloth/425939',(0,-1,0))
def table():
    p=Mesh('TeaTable');B=p.box;T=p.tube
    x=-1.776;z=-1.63
    legs(p,x,.704,z,.899,1.391)
    B((x,.737,z),(.952,.062,1.444),oak,.025)
    B((x,.769,z),(.965,.014,1.461),'fabric',.005)
    for s in [-1,1]:
        B((x+s*.477,.721,z),(.014,.104,1.431),flower,.004)
        B((x,.707,z+s*.724),(.934,.128,.015),flower,.004)
    # Cup, saucer, spoon, paper packet and a chipped sugar bowl.
    cup(p,-1.478,.776,-1.756)
    T((-1.384,.782,-1.859),(-1.532,.783,-1.94),.006,nickel,7)
    p.orb((-1.542,.784,-1.945),(.027,.008,.016),nickel,10,4,rot(y=-32))
    p.lathe((-1.971,.776,-1.623),[(0,.056),(.014,.078),(.085,.091),(.122,.071),(.134,.079),(.142,.077),(.165,.032)],porcelain,21)
    p.orb((-1.971,.957,-1.623),(.019,.018,.02),gold)
    p.lathe((-1.817,.776,-1.289),[(0,.058),(.02,.086),(.076,.14),(.086,.139),(.077,.128),(.032,.069)],'glass/9eb0ad',24)
    for j in range(4):
        a=.42+j*1.571
        p.orb((-1.817+.071*cos(a),.876,-1.289+.071*sin(a)),(.053,.056,.052),['render/ae3521','render/965328','render/b67336','render/a33322'][j],13,8)
    B((-2.104,.862,-2.111),(.207,.173,.131),'paper')
    paper(p,6,(-2.,.866,-2.111),.13,.159,90,m='labels')
    # Chair and a folded newspaper
    p.set((-1.743,0,-2.738),rot(y=171))
    legs(p,0,.421,0,.443,.43)
    B((0,.474,0),(.461,.063,.461),oak,.019)
    for k in [-1,1]:B((.187*k,.727,-.184),(.043,.562,.049),walnut,.012)
    B((0,.91,-.187),(.418,.171,.05),oak,.019)
    B((0,.512,0),(.266,.015,.344),'paper',.003,rot(y=11))
    p.quad((0,.52,0),.254,.338,'labels',rectuv(0,3,8,8),rot(x=-90,y=11))
    p.set()
    plant(p,-1.255,.9215,-.334,.086)
    plant(p,-4.63,.9215,-.381,.099)
    plant(p,-3.956,.9215,-.345,.078)
    p.finish(where=(0,0,0))
    p=Mesh('TeaLeaves')
    p.box((0,.093,0),(.082,.186,.142),'paper/a6312b',.009)
    for k in [-1,1]:paper(p,0,(.0414*k,.094,0),.139,.183,90*k,m='labels')
    p.finish(where=(-1.844,.779,-1.94))
    p=Mesh('Poured')
    p.tube((0,.083,0),(0,.092,0),.046,tea,26)
    p.finish(where=(-1.478,.78,-1.756))
    p=Mesh('FruitGift')
    mandarin(p,(0,.042,0));mandarin(p,(-.119,.042,-.03))
    p.finish(where=(-1.686,.781,-1.457))
def lounge():
    p=Mesh("Living")
    B=p.box;T=p.tube
    # Wall carpet and hanging rail with brass rings.
    T((-5.808,2.407,-.726),(-5.808,2.407,-3.92),.017,oak)
    for z in [-.755,-3.901]:T((-5.809,2.407,z),(-5.91,2.407,z),.024,steel)
    for i in range(16):
        z=-.898-.189*i
        T((-5.803,2.328,z),(-5.805,2.413,z),.008,nickel,7)
    p.quad((-5.797,1.579,-2.308),2.969,1.55,'rug',(0,0,1,1),rot(y=90))
    B((-4.074,.045,-2.848),(2.203,.021,3.471),'cloth/443e33',.004)
    p.quad((-4.077,.056,-2.844),3.459,2.191,'rug/82949c',(0,0,1,1),rot(x=-90,y=90))
    for k in [-1,1]:
        for j in range(131):
            x=-5.15+j*.01658
            z=-2.844+k*1.721
            p.line([(x,.051,z),(x+.003,.038,z+.016*k),(x+.008*sin(3.14*j/13),.038,z+k*r(.048,.078))],.0037,linen,4)
    for j in range(201):
        z=-3.784+j*.01472
        p.line([(-5.798,.812,z),(-5.797,.78,z-.004),(-5.797,r(.711,.761),z-.003)],.0037,linen,4)
    # Convertible couch. Corduroy seat backs and piping.
    p.set((-5.342,0,-2.291),rot(y=90))
    legs(p,0,.177,0,2.467,.891)
    B((0,.243,0),(2.338,.214,.876),walnut,.037)
    for k in [-1,1]:
        B((k*1.177,.464,.016),(.167,.377,.933),maroon,.067)
        B((k*1.177,.674,.022),(.165,.068,.946),walnut,.026)
        B((k*.556,.413,.089),(1.092,.203,.767),'cloth/95624c',.086)
        B((k*.554,.714,-.309),(1.11,.719,.214),'cloth/87563e',.102,rot(x=-11))
        for j in range(4):p.orb((k*(.214+.223*j),.764,-.206),(.016,.016,.01),walnut,8,4)
        p.line([(k*.038,.48,.441),(k*.994,.48,.441),(k*1.052,.48,.416),(k*1.066,.48,.349)],.006,'cloth/c7a283',6)
        fixtures.cushion(p,(k*.818,.723,-.024),(.446,.461,.216),'wool/d18c64' if k==-1 else 'wool/bcae84',rot(x=-16,y=k*-23,z=k*-17),k)
    p.set()
    cabinet(p,-2.768,-2.017,1.947,.496,.471,walnut,oak,-90)
    # CRT in a woodgrain case. The image itself toggles with the switch.
    p.set((-2.806,.596,-2.121),rot(y=-90))
    for k in [-1,1]:
        B((k*.247,.031,-.044),(.078,.082,.336),black,.011)
    B((0,.349,-.112),(.726,.474,.342),black,.041)
    for i in range(25):
        x=-.311+i*.026
        B((x,.582,-.221),(.012,.018,.061),'metal/171a1c',.003)
    B((0,.346,.014),(.879,.598,.332),walnut,.037)
    B((-.064,.346,.173),(.668,.524,.079),black,.036)
    B((-.064,.345,.206),(.622,.477,.086),'glass/252a30',.039)
    B((.334,.348,.176),(.121,.516,.066),darksteel,.019)
    p.quad((.334,.594,.212),.113,.028,'dials',rectuv(0,5,2,8))
    for i in range(11):B((.333,.143+.014*i,.213),(.1,.007,.017),black)
    for y in [.367,.499]:
        T((.337,y,.202),(.337,y,.23),.046,black,13)
        B((.338,y,.236),(.011,.058,.018),ivory,.004,rot(z=27))
    p.lathe((0,.645,0),[(0,.076),(.041,.049)],black,14)
    for k in [-1,1]:
        T((0,.684,0),(.229*k,.95,-.106),.005,steel,8)
        T((.226*k,.946,-.105),(.381*k,1.164,-.179),.003,nickel,7)
        p.orb((.381*k,1.164,-.179),(.008,.008,.008),black,8,5)
    p.set()
    for j in range(4):
        B((-2.793,.613+.034*j,-1.32),(.271,.034,.181),['cloth/755949','paper','cloth/41786e','paper'][j],.005,rot(y=j*4))
    # Books and old framed snapshots.
    cabinet(p,-4.344,-5.317,2.392,.5,.732,walnut,oak,0)
    B((-4.339,1.513,-5.545),(2.386,1.356,.041),walnut)
    for i in [-1,1]:
        B((-4.351+1.151*i,1.554,-5.342),(.049,1.482,.423),oak,.005)
    for j in range(3):
        y=1.435+.403*j
        B((-4.35,y,-5.332),(2.436,.046,.481),oak,.006)
        if j<2:
            for i in range(27):
                x=-5.418+.053*i;h=r(.227,.34)
                col=random.choice(['384a57','634238','c3a17e','5f6349','593139','916f45'])
                B((x,y+h*.5+.023,-5.348),(.051,h,.222),'cloth/'+col,.006)
                for b in [.052,h-.019]:B((x,y+b,-5.235),(.05,.009,.009),gold)
    for i in range(3):
        x=-3.852+i*.191
        p.lathe((x,1.458,-5.284),[(0,.048),(.011,.047),(.015,.011),(.092,.011),(.144,.053),(.211,.051)],'glass/98a58c',13)
    ptext=paper
    B((-3.65,.887,-5.142),(.482,.061,.373),'cloth/91382c',.016,rot(y=-7))
    p.quad((-3.652,.918,-5.126),.33,.27,'blocks',rectuv(2,7,8,8),rot(x=-90,y=-7))
    # Wall clock with independent hour/minute pointers.
    p.set((-.018,0,-3.64))
    T((.592,2.092,-.021),(.592,2.092,.018),.209,walnut,25)
    paper(p,47,(.592,2.092,.022),.31,.311)
    p.finish(where=(0,0,0))
    p=Mesh('TimeFinger')
    p.box((0,.061,0),(.01,.129,.008),black,.003)
    p.finish()
    p=Mesh("TVScreen")
    # Curved cathode ray surface and an inset, rounded black mask.
    def crt(i,j):
        x=i/22.;y=j/16.
        return ((x-.5)*.597,(y-.5)*.446,.035+.017*(1.-4.*((x-.5)**2+(y-.5)**2)))
    for i in range(22):
        for j in range(16):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            p.face([crt(x,y) for x,y in q],'tv',uv=[(x/22.,y/16.) for x,y in q],smooth=True)
    p.finish()
def telephone():
    p=Mesh('Landline');B=p.box;T=p.tube
    cl='metal/773022'
    B((0,.044,0),(.322,.085,.243),cl,.031)
    B((0,.085,-.008),(.282,.121,.221),cl,.029,rot(x=13))
    p.set((0,.144,.032),rot(x=13))
    T((0,-.019,0),(0,.017,0),.083,ivory,26)
    T((0,.016,0),(0,.027,0),.074,darksteel,26)
    T((0,.027,0),(0,.031,0),.034,ivory,21)
    for i in range(10):
        a=.483+i*.528
        T((.057*cos(a),.027,.057*sin(a)),(.057*cos(a),.029,.057*sin(a)),.0128,black,16)
        T((.057*cos(a),.029,.057*sin(a)),(.057*cos(a),.0294,.057*sin(a)),.0114,ivory,16)
        p.quad((.057*cos(a),.0296,.057*sin(a)),.0156,.0156,'dials',rectuv(i%8,i//8,8,8),rot(x=-90))
    p.quad((0,.0313,.0),.049,.024,'dials',rectuv(0,1,2,4),rot(x=-90))
    p.set()
    for k in [-1,1]:
        B((k*.091,.144,-.084),(.071,.142,.073),cl,.017)
    # Flexible lead is drawn by the game. Keep both strain-relief sleeves on the hardware.
    T((-.129,.046,-.034),(-.174,.046,-.034),.0118,black,12,.0064)
    T((-.155,.046,-.034),(-.163,.046,-.034),.0141,cl,15)
    for k in [-1,1]:
        T((k*.142,.082,-.08),(k*.139,.145,-.079),.009,black,12)
    p.finish()
    p=Mesh('HomeReceiver')
    p.box((0,0,0),(.294,.045,.069),cl,.018)
    p.tube((-.145,-.016,0),(-.201,-.015,0),.0117,black,12,.0067)
    for k in [-1,1]:
        p.lathe((.142*k,0,0),[(-.076,.042),(-.074,.047),(-.07,.049),(-.058,.049),(-.056,.046),(-.011,.038),(.017,.041),(.026,.039),(.031,.031)],cl,24)
        p.lathe((.142*k,0,0),[(-.059,.0492),(-.056,.0492)],'metal/511916',24,caps=False)
        for j in range(9):
            a=2*pi*j/9
            p.tube((.142*k+.021*cos(a),-.077,.021*sin(a)),(.142*k+.021*cos(a),-.075,.021*sin(a)),.0038,black,8)
    p.finish()
living_shell();stove();table();lounge();telephone()
export('flat')
