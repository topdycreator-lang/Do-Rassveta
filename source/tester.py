"""Small independent parts of the 4.5 V tester on the garage workbench.
The pivot of the analogue meter is the mesh origin, likewise the three keys.
All coordinates here are metres, in the same orientation as Godot."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(91411)
body="joinery/7b9b8a";edge="oxidized/829690";iron="metal/99968b"
black="leather/2a2826";label="paper/ffedcb";brass="metal/ac8650";wood="wood/b1865f"
pin="metal/cac7b7";bake="metal/4e392e";ins="iron/6a4633"
red="metal/933924"
def paper(p,at,d,src,R=None):
    x,y,w,h=src; region=((x+2)/1024.,(y+2)/1024.,(w-4)/1024.,(h-4)/1024.)
    p.quad(at,*d,"benchprint",region,R)
def bolt(p,x,y,z,r=.0089):
    p.tube((x,y,z-.002),(x,y,z+.004),r,pin,12,r*.88)
    p.box((x,y,z+.0048),(.002,r*1.35,.002),black,.0004,rot(z=random.uniform(-84,84)))
def key(p,x,y):
    # Three bakelite buttons return independently.
    p.tube((x,y,.04),(x,y,.061),.054,black,20)
    p.tube((x,y,.056),(x,y,.068),.0444,pin,21,.043)
    p.tube((x,y,.064),(x,y,.077),.0382,black,20)
def terminals(p,x,y):
    for sign in (-1,1):
        cx=x+sign*.0267
        p.tube((cx,y,.047),(cx,y,.077),.0116,black if sign<0 else red)
        p.tube((cx,y,.075),(cx,y,.09),.0082,brass,10)
        p.line([(cx,y,.081),(cx+.008*sign,y+.016,.081),(cx+.013*sign,y+.035,.058),(cx+.013*sign,y+.035,.044)],.0026,black if sign<0 else red,7)
p=Mesh("Tester");B=p.box;T=p.tube
B((0,0,-.015),(1.032,.716,.129),wood,.015)
B((0,0,.032),(1.016,.706,.031),body,.013)
for sign in (-1,1):
    B((0,.348*sign,.048),(1.017,.019,.018),edge,.004)
    B((.502*sign,0,.047),(.02,.702,.02),edge,.003)
    B((.395*sign,-.374,-.021),(.094,.049,.233),black,.012)
    B((.395*sign,-.388,-.021),(.079,.021,.225),bake,.007)
    for k in (-1,1):
        bolt(p,.49*sign,.324*k,.048)
    for k in (-.11,.138):bolt(p,.501*sign,k,.057,.0068)
B((-.095,0,.047),(.016,.68,.017),edge,.004)
# Overall nameplate and the thin, scored line engraved in its bakelite frame.
B((.194,.297,.049),(.494,.062,.015),black,.006)
paper(p,(.194,.297,.057),(.487,.054),(0,747,1017,111))
for y in (-.293,.016):
    B((.194,y,.044),(.46,.005,.012),body,.002)
for sign in [-1,1]:bolt(p,.194+.234*sign,.297,.057,.0068)
# Dial frame, glass, needles have different depth to avoid shimmer on mobile.
x=-.295;y=.162
B((x,y,.065),(.366,.302,.058),black,.022)
B((x,y,.094),(.348,.272,.024),bake,.013)
B((x,y,.103),(.322,.229,.014),label,.005)
paper(p,(x,y,.1108),(.314,.222),(0,0,644,454))
for i in [-1,1]:
    for j in [-1,1]:bolt(p,x+.163*i,y+.126*j,.104)
    B((x+.161*i,y,.113),(.006,.231,.026),black,.002)
    B((x,y+.114*i,.113),(.326,.006,.026),black,.002)
T((x,y-.070,.106),(x,y-.070,.122),.015,bake,18)
bolt(p,x,y-.07,.122,.0095)
p.quad((x,y,.129),.322,.228,'clear')
for i,cx in enumerate([-.422,-.295,-.168]):
    key(p,cx,-.129)
    B((cx,-.033,.049),(.113,.045,.0095),label,.003)
    paper(p,(cx,-.033,.0546),(.111,.04),(340*i,614,328,112),rot(z=random.uniform(-1.5,1.5)))
B((-.29,-.263,.047),(.365,.125,.024),black,.009)
B((-.389,-.264,.059),(.138,.105,.018),bake,.006)
paper(p,(-.385,-.261,.0689),(.127,.04),(598,878,416,118))
# Dry cell holder on the instrument. The retaining strip goes across its foot.
B((-.202,-.263,.065),(.119,.116,.016),edge,.004)
for s in (-1,1):
    B((-.201+.044*s,-.274,.082),(.011,.093,.05),iron,.003)
    bolt(p,-.201+.044*s,-.303,.107,.005)
B((-.201,-.311,.088),(.091,.018,.042),iron,.005)
terminals(p,-.201,-.208)
for r in range(2):
    for c in range(3):
        i=r*3+c
        x=-.009+c*.187;y=.163-.274*r
        # The ceramic holders are threaded and held by two small countersunk screws.
        T((x,y,.042),(x,y,.058),.082,black,23)
        T((x,y,.056),(x,y,.068),.077,'ceramic/e6d6ae',24,.072)
        T((x,y,.063),(x,y,.081),.0595,'ceramic/e6d6ae',24,.05)
        for k in [-1,1]:bolt(p,x+.065*k,y,.068,.0056)
        for j in range(4):T((x,y,.082+.007*j),(x,y,.089+.007*j),.046-j*.0006,bake,18,.041)
        T((x,y,.101),(x,y,.116),.0418,brass,16)
        B((x,y-.119,.049),(.093,.059,.011),label,.003,rot(z=1-i%4))
        paper(p,(x,y-.119,.0555),(.088,.057),(166*i,481,160,119),rot(z=1-i%4))
        for k in [-1,1]:bolt(p,x+.038*k,y-.119,.056,.0031)
# A cloth-covered cable and a couple of sprung steel clips on the top surface.
p.line([(-.422,.237,-.064),(-.388,.349,-.036),(-.231,.376,-.032),(-.074,.379,-.052),(.009,.354,-.032),(.018,.304,-.057)],.009,black)
for k in [-.291,-.108]:
    B((k,.36,-.042),(.019,.011,.077),iron,.003)
    B((k,.37,-.042),(.012,.024,.038),iron,.003)
p.finish(where=(0,0,0))
p=Mesh("MeterPointer")
p.box((0,.064,0),(.0032,.133,.003),black,.0006)
p.box((0,.122,.001),(.0035,.032,.002),'metal/b4382c',.0006)
p.tube((0,0,-.004),(0,0,.002),.008,brass,11)
p.finish(where=(-.295,.092,.1163))
p=Mesh("TestPush")
p.lathe((0,0,0),[(-.009,.033),(.015,.033),(.029,.0327),(.035,.028),(.037,.024)],"metal/822f20",22,rot(x=90))
p.tube((0,0,.036),(0,0,.038),.019,"metal/b74931",16)
p.finish(where=(-.295,-.129,.072))
p=Mesh("DryCell")
p.box((0,0,0),(.072,.093,.025),'paper/b38832',.0036)
for s in (-1,1):
    p.box((0,.045*s,0),(.071,.006,.0252),black,.002)
    p.box((.023*s,.054,0),(.007,.018 if s>0 else .024,.0012),brass,.0003,rot(x=s*9))
    p.box((0,.022*s,.0123),(.068,.005,.0008),label)
paper(p,(0,0,.0133),(.071,.09),(656,0,367,467))
p.finish(where=(-.201,-.262,.085))
for i,m in enumerate(["enamel/f3b04e","enamel/5c94b6","enamel/c94832"]):
    p=Mesh("TestBulb"+str(i))
    p.tube((0,0,-.023),(0,0,.009),.033,'metal/968369',20)
    for j in range(3):
        h=-.021+j*.008
        p.tube((0,0,h),(0,0,h+.006),.035,'metal/b1a27f',22,.033)
    p.lathe((0,0,0),[(.004,.032),(.022,.032),(.038,.037),(.058,.048),(.079,.056),(.096,.057),(.116,.052),(.132,.043),(.145,.028),(.15,.017),(.152,.003)],m,19,rot(x=90))
    p.finish(where=(-.009+.187*i,.163,.114))
p=Mesh("LampTray")
for s in [-1,1]:
    p.box((0,.064,.183*s),(.505,.126,.024),wood,.007)
    p.box((.241*s,.064,0),(.023,.126,.359),wood,.005)
    p.box((s*.083,.063,0),(.014,.081,.341),wood,.003)
    for side in (-1,1):bolt(p,.234*s,.038+.029*side,.195,.0046)
p.box((0,.014,0),(.493,.028,.373),wood,.005)
p.box((0,.031,0),(.464,.008,.342),'cloth/675b46',.003)
p.box((-.003,.066,.195),(.295,.072,.005),label,.002,rot(z=-2))
paper(p,(-.003,.066,.1985),(.288,.061),(0,878,575,118),rot(z=-2))
p.finish(where=(-.873,-.3985,.144))
export("tester")

