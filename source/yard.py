"""The common fir, hockey box, play equipment, waste enclosure, garages and Lev's workbench."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(67349)
rr=random.uniform
cream="joinery/e9dfba";blue="oxidized/3b84a2";red="oxidized/b94132";yellow="iron/d2a041";steel="metal/b0b9be";dry="wood/bca97e";pine="wood/583f33";dark="iron/383634";green="oxidized/528068"
def plaque(p,s,c,w,h,a=0):p.quad(c,w,h,'signs',signuv(s),rot(y=a))
def mark(p,n,c,w,h,a=0):p.quad(c,w,h,'labels',rectuv(n%8,n//8,8,8),rot(y=a))
def fir():
    p=Mesh('Fir')
    p.tube((0,0,0),(0,5.807,0),.176,'bark',11,.023)
    for i in range(4):
        y=i*.087+.074
        p.box((0,y,0),(1.93,.105,.186),pine,.011,rot(y=i*45))
    for i in range(16):
        y=.94+i*.297;length=(1.1-y/6.09)*1.688
        n=max(4,14-i//2)
        for j in range(n):
            a=i*1.897+tau*j/n
            u=V((cos(a),0,sin(a)))
            t=V((-sin(a),0,cos(a)))
            base=V((0,y,0))
            e=base+u*(rr(.9,1.213)*length)+V((0,rr(-.63,-.162)*length,0))
            p.tube(base,e,.027*(length+.27),'bark/766655',5,.005,False)
            for k in range(2 if i<11 else 3):
                v=(t*.639+V((0,.244*(-1 if k%2==0 else 1),0)))*length
                s=base+V((0,.03-.098*k,0))
                f=e+u*.247+V((0,.1*(k-1),0))
                p.face([s-v,s+v,f+v,f-v],'needles',uv=[(0,0),(1,0),(1,1),(0,1)])
            if i<11 and j%2==0:
                c=base.lerp(e,.664)+V((0,.034,0))
                p.orb(c,(length*.22,.046,length*.136),'snow',8,4,rot(z=-16,y=-math.degrees(a)))
    for j in range(7):
        a=tau*j/7;v=V((cos(a)*.31,0,sin(a)*.31))
        p.face([V((0,4.789,0))-v,V((0,4.789,0))+v,V((0,5.875,0))+v,V((0,5.875,0))-v],'needles',uv=[(0,0),(1,0),(1,1),(0,1)])
    p.finish(where=(0,0,0))
    p=Mesh('Festoon')
    last=None
    for i in range(163):
        h=.73+i*.029
        a=i*.235
        r=(6.426-h)*.322
        pt=V((cos(a)*r,h+.078*sin(a*6),sin(a)*r))
        if last is not None:p.tube(last,pt,.007,'metal/242f28',5,caps=False)
        last=pt
        if i%2==0:
            p.tube(pt,pt-V((0,.064,0)),.019,dark,6)
            p.orb(pt-V((0,.098,0)),(.048,.072,.048),'festoon/'+['f45c39','fcd257','60b4fd','fce8b7','ff7a45','6cd08e'][(i//2)%6],8,4)
    for z in [0,.039]:
        pts=[(sin(i*pi/5)*(.428 if i%2==0 else .185),5.845+cos(i*pi/5)*(.428 if i%2==0 else .185),z) for i in range(11)]
        p.line(pts,.031,'festoon/ff5520',6)
    p.finish(where=(0,0,0))
    p=Mesh('Splices')
    p.box((0,.53,0),(.831,1.083,.133),dry,.027)
    p.box((0,.877,.029),(.931,.459,.202),green,.021)
    for i in range(3):
        p.tube((.228*(i-1),.893,.123),(.228*(i-1),.893,.207),.071,dark,12)
        p.tube((.228*(i-1),.893,.191),(.228*(i-1),.893,.226),.05,'metal/684829',12)
    p.box((0,1.132,.021),(.933,.045,.219),'snow',.018)
    for s in [-1,1]:
        p.box((s*.311,.331,-.064),(.071,.72,.066),dry,.009)
        p.box((s*.385,.867,.144),(.033,.372,.042),'metal/515647',.006)
        for t in [-1,1]:
            p.tube((s*.387,.864+.15*t,.152),(s*.387,.864+.15*t,.175),.014,'metal/bab39d',8)
    p.line([(.39,.87,0),(.405,.711,.024),(.418,.587,.072),(.411,.276,.091),(.401,.176,.085),(.366,.097,.083),(.336,.055,.092),(.231,.029,.105),(.171,.016,.099),(.084,.014,-.028),(-.038,-.014,-.114)],.014,dark)
    p.line([(-.221,.785,-.061),(-.209,.756,-.344),(-.136,.703,-.749),(.0,.665,-1.757)],.012,dark)
    p.line([(-.344,.188,.068),(-.148,.201,.068),(.169,.192,.068),(.37,.188,.068)],.0018,'metal/5d5237')
    for s in [-1,1]:p.orb((.29*s,.059,.067),(.176,.081,.099),'snow',14,8)
    p.box((.0,.481,.071),(.367,.151,.032),'metal/30322d',.014)
    p.quad((0,.485,.088),.281,.127,'dials',rectuv(3,3,4,4))
    p.finish(where=(2,0,0))
def playground():
    p=Mesh('Swing')
    for x in [-1.871,1.871]:
        for s in [-1,1]:
            p.tube((x,.031,.997*s),(x,2.697,0),.061,blue,10)
            p.tube((x,.0,.997*s),(x,.23,.923*s),.096,'aged',9)
        p.tube((x,.9,.718),(x,.9,-.718),.039,blue,9)
    p.tube((-1.953,2.696,0),(1.953,2.696,0),.066,red)
    p.tube((-1.953,2.762,0),(1.953,2.762,0),.041,'snow')
    for x in [-.812,.812]:
        for s in [-1,1]:
            p.tube((x+s*.338,2.678,0),(x+s*.277,.538,.173),.016,dark,7)
            p.tube((x+s*.276,.525,-.046),(x+s*.276,.529,.391),.024,yellow,8)
            p.tube((x+s*.276,.526,-.046),(x+s*.276,.864,-.117),.021,yellow,8)
        p.box((x,.496,.141),(.643,.069,.433),dry,.023)
        p.box((x,.54,.174),(.575,.031,.369),'snow',.013)
        p.box((x,.788,-.066),(.608,.137,.072),blue,.011,rot(x=-12))
    p.finish()
    p=Mesh('Slide')
    for s in [-1,1]:
        x=.461*s
        for z in [-.594,.507]:
            p.tube((x,0,z),(x,2.52,z),.049,red)
        p.tube((x,.0,-1.9),(x,2.404,-.617),.031,yellow)
        p.tube((x,2.482,-.594),(x,2.482,.532),.049,blue)
        p.box((x,2.54,-.051),(.081,.031,1.028),'snow')
    for i in range(8):
        p.tube((-.444,.206+i*.215,-1.772+i*.116),(.444,.206+i*.215,-1.772+i*.116),.031,blue)
    p.box((0,1.667,0),(1.053,.145,1.188),dry,.038)
    p.box((0,1.749,0),(1.007,.076,1.161),'snow',.031)
    path=[(1.738,.496),(1.699,.812),(1.567,1.1),(.405,2.981),(.289,3.309),(.247,3.787)]
    for (y,z),(y2,z2) in zip(path,path[1:]):
        p.face([(-.432,y,z),(.432,y,z),(.432,y2,z2),(-.432,y2,z2)],steel,(0,1,0))
        for x in [-.441,.441]:
            for h in [0,.071,.142]:
                p.tube((x,y+h,z),(x,y2+h,z2),.052,blue if h==0 else red)
            p.tube((x,y+.198,z),(x,y2+.198,z2),.023,'snow')
    p.finish()
    p=Mesh('Sand')
    for r in range(4):
        p.set((0,0,0),rot(y=r*90))
        p.box((0,.214,1.314),(2.782,.374,.14),blue if r%2 else red,.032)
        p.box((0,.418,1.314),(2.801,.066,.241),dry,.018)
        p.box((0,.483,1.314),(2.796,.069,.217),'snow',.023)
    p.orb((0,.071,0),(1.57,.364,1.506),'snow',16,7)
    p.finish()
    p=Mesh('Shovel')
    p.box((0,.06,0),(.187,.037,.219),red,.017)
    for s in [-1,1]:p.box((.086*s,.085,0),(.026,.055,.205),red,.011)
    p.tube((0,.059,-.07),(0,.113,-.627),.024,yellow,8)
    p.box((0,.117,-.663),(.149,.052,.064),blue,.022)
    p.finish()
    p=Mesh('Snowman')
    for d,y in [(.59,.347),(.439,1.107),(.353,1.731)]:p.orb((0,y,0),(d,d*1.07,d),'snow',19,11)
    for s in [-1,1]:
        p.orb((.147*s,1.809,.317),(.039,.04,.047),dark)
        p.tube((.36*s,1.212,.0),(.841*s,1.454,-.03),.039,pine,7,.019)
    for j in range(3):p.orb((0,1.367-.196*j,.412),(.036,.034,.024),dark,9,6)
    p.tube((0,1.707,.327),(.07,1.623,.584),.067,'render/ce5317',9,.01)
    p.tube((-.026,1.971,0),(.048,2.306,0),.268,blue,15,.213)
    p.tube((.048,2.306,0),(.051,2.332,0),.213,'snow',15,.181)
    p.finish()
    p=Mesh('Sledge')
    for s in [-1,1]:
        p.line([(.209*s,.079,-.545),(.209*s,.078,.494),(.209*s,.153,.587),(.209*s,.246,.604),(.209*s,.264,.339),(.209*s,.237,-.474),(.209*s,.085,-.507)],.027,blue)
    for j in range(9):p.box((0,.278,-.416+j*.097),(.486,.036,.079),[dry,red,blue][j%3],.009)
    p.line([(0,.236,.518),(.142,.06,.86),(-.29,.022,1.184),(-.17,.019,1.382)],.009,dark,6)
    p.finish()
def refuse():
    p=Mesh('Skip')
    p.lathe((0,0,0),[(.076,.54),(.183,.582),(1.064,.737),(1.106,.732)],green,4,rot(y=45))
    p.lathe((0,0,0),[(1.11,.684),(1.131,.687)],dark,4,rot(y=45))
    for i in range(3):p.orb((rr(-.22,.22),1.11,rr(-.27,.27)),(.201,.197,.242),'metal/383734',11,6)
    p.orb((.214,1.13,-.19),(.251,.111,.332),'snow')
    for s in [-1,1]:
        p.box((0,1.11,.531*s),(1.13,.082,.081),green,.017)
        p.box((.528*s,1.11,0),(.082,.083,1.12),green,.014)
        p.box((0,1.174,.537*s),(1.081,.044,.076),'snow',.019)
        for u in [-1,1]:p.tube((.38*u,.092,.3*s),(.38*u,.092,.371*s),.091,dark)
    p.finish()
    p=Mesh('Enclosure')
    p.box((0,.035,0),(7,.12,3.322),'aged')
    for i in [-1,1]:
        p.box((3.392*i,.93,0),(.137,1.823,3.32),'weather/9e9e88')
        p.box((3.392*i,1.866,0),(.179,.098,3.388),'snow')
    p.box((0,.913,-1.564),(6.831,1.821,.128),'weather/b2a594')
    p.box((0,1.872,-1.562),(6.973,.126,.177),'snow')
    plaque(p,'dump',(0,1.598,-1.482),2.54,.267)
    p.finish()
def hockey():
    p=Mesh('Rink')
    p.box((0,.013,0),(12.85,.096,16.861),'ice')
    for i in [-1,1]:
        p.box((0,.066,4.54*i),(12.91,.006,.061),'ice/8699b1')
        p.box((0,.068,6.47*i),(12.91,.006,.049),'ice/d97473')
    p.box((0,.067,0),(12.91,.01,.105),'ice/b37477')
    for i in range(32):
        a=tau*i/32
        p.box((sin(a)*1.61,.067,cos(a)*1.61),(.324,.014,.073),'ice/b57073',R=rot(y=math.degrees(a)))
    for s in [-1,1]:
        for h in [-1,1]:
            x=1.237*s
            p.tube((x,.06,h*6.467),(x,1.297,h*6.467),.047,red)
            p.tube((x,.06,h*7.41),(x,1.297,h*6.467),.034,red)
        p.tube((-1.24,1.292,s*6.467),(1.24,1.292,s*6.467),.045,red)
        p.tube((-1.24,.073,s*7.41),(1.24,.073,s*7.41),.045,red)
        for i in range(23):p.tube(((i-11)*.109,.073,s*7.41),((i-11)*.109,1.271,s*6.467),.006,cream,4)
        for i in range(11):p.tube((-1.229,.163+i*.1,s*(7.343-.078*i)),(1.229,.163+i*.1,s*(7.343-.078*i)),.006,cream,4)
    for j in range(4):
        p.set(rotation=rot(y=90*j))
        count=13 if j%2==0 else 17
        for i in range(count):
            x=i-count//2
            if j==1 and abs(x)<1.1:continue
            z=8.443 if j%2==0 else 6.465
            p.box((x,.608,z),(.987,1.173,.136),cream)
            p.box((x,.141,z),(.997,.173,.18),blue)
            p.box((x,1.195,z),(1,.064,.18),red)
            p.box((x,1.257,z),(.999,.076,.151),'snow',.021)
            p.box((x-.452,.59,z+.105),(.086,1.158,.065),dry)
    p.finish(where=(19,0,0))
    p=Mesh("Scores")
    for s in [-1,1]:p.box((s*.861,1.17,0),(.116,2.411,.119),green)
    p.box((0,1.615,.027),(2.128,1.338,.165),'wood',.035)
    p.box((0,1.62,.127),(2.017,1.213,.045),'oxidized/416767')
    p.box((0,2.336,0),(2.223,.148,.241),'snow',.033)
    plaque(p,'event',(-.651,1.624,.168),.502,.843)
    for j in range(3):mark(p,58+j,(-.103+.389*j,1.55,.165),.339,.277)
    mark(p,55,(.257,1.956,.166),.769,.348)
    mark(p,61,(.263,1.203,.166),.452,.264)
    p.finish()
fir();playground();refuse();hockey()
export('yard')
