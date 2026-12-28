"""Gloves, items and moving mechanical parts for near-field interactions."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(5193)
wool='wool/5d554d';palm='leather/403936';seam='wool/766658';texture='wool/706757';sleeve='cloth/35423c'
def glove(point):
    p=Mesh("PressHand" if point else "GlovedHand")
    # Y points towards fingertips. The forearm widens into the parka.
    p.lathe((0,0,0),[(-.54,.118,.13),(-.39,.099,.108),(-.29,.091,.089),(-.237,.086,.093,.008,.009),(-.212,.087,.079,-.007,0),(-.183,.089,.082,-.004,0),(-.146,.079,.075,.006,.002),(-.127,.084,.079,.009,.004),(-.108,.076,.076,.004,.003),(-.094,.073,.067),(-.076,.081,.074),(-.045,.081,.068),(-.038,.072,.067),(-.037,.058,.053)],sleeve,24)
    for j in range(2):
        pts=[]
        for i in range(27):
            a=i*tau/26
            pts.append((.081*cos(a),-.059+.006*j,.074*sin(a)))
        p.line(pts,.0014,'cloth/61644e',5)
    p.lathe((0,0,0),[(-.068,.061,.06),(-.04,.062,.054),(-.006,.057,.047),(.006,.054,.046),(.012,.05,.043)],texture,22)
    for i in range(54):
        a=i*tau/54
        p.tube((.061*cos(a),-.041,.054*sin(a)),(.055*cos(a),.008,.047*sin(a)),.0019,"cloth/5a584c",5,caps=False)
    p.lathe((0,0,0),[(-.018,.046,.035),(.012,.048,.038),(.032,.047,.032),(.061,.054,.031),(.091,.056,.033),(.11,.055,.029),(.121,.047,.024),(.131,.036,.021)],wool,22)
    p.orb((-.009,.071,-.016),(.046,.048,.021),palm,16,9)
    for j in range(4):
        x=(j-1.5)*.026
        l=[.095,.1,.094,.072][j]
        angle=(-5 if j==0 and point else -48-j*9 if point else -18-6*j)
        deform=rot(x=angle,z=(1.5-j)*-2)
        a=V((x,.101,.001))
        ph=[];v0=a
        for t,r in [(0,.014),(.19,.015),(.38,.014),(.47,.015),(.59,.013),(.75,.0134),(.885,.0127),(.951,.0097),(.99,.006),(1,.002)]:
            q=rot(x=angle*t*1.18,z=(1.5-j)*-2.)@V((0,t*l,0))
            ph.append((q.y,r,r*1.04,q.x,q.z))
        p.lathe(a,ph,wool,11)
        for side in [-1,1]:
            pts=[a+V((xx+side*r*.94,yy,zz+.003)) for yy,r,rz,xx,zz in ph]
            p.line(pts,.0011,seam,5)
    p.lathe((-.033,.031,-.011),[(0,.02,.02),(.026,.025,.02,-.018,-.012),(.054,.021,.021,-.027,-.03),(.071,.018,.018,-.023,-.036),(.084,.016,.017,-.019,-.041),(.093,.011,.011,-.014,-.043),(.098,.004,.004,-.011,-.044)],wool,13)
    for j in range(3):
        pts=[]
        for i in range(7):
            x=(j-1)*(.011+.0022*i)
            y=.031+.0127*i
            pts.append((x,y,.032*sqrt(max(.1,1-(x/.054)**2))+.001))
        p.line(pts,.0014,seam,6)
    p.finish(where=(0 if point else .38,.542,0))
glove(False)
glove(True)
for i,c in enumerate(['ed402a','ffbf32','58a4f7']):
    p=Mesh('LampGlass'+str(i))
    p.lathe((0,0,0),[(0,.046),(.053,.04),(.083,.057),(.126,.075),(.169,.063),(.198,.04),(.205,.007)],'festoon/'+c,14,rot(x=90))
    p.finish(where=(i*.17,0,0))
p=Mesh('TeaPacket')
p.box((0,0,0),(.158,.244,.114),'paper/9c3524',.008)
for a in [0,180]:p.quad((0,0,.058 if a==0 else -.058),.151,.237,'labels',rectuv(0,0,8,8),rot(y=a))
p.finish()
p=Mesh('Pouring')
p.lathe((0,0,0),[(0,.006),(.35,.007),(.55,.008),(.92,.011),(1,.009)],'clear/c6a978',10)
p.finish()
p=Mesh('SpoutFlash')
p.tube((0,0,-.002),(0,0,.004),.018,'lamp/ffbc6c',11)
p.finish()
def grasp(name,r):
    p=Mesh(name)
    # The origin lies on the handle axis. The palm follows the cylinder, fingers
    # wind forward, and a separate cuff pivots behind the wrist.
    z=r+.027
    p.lathe((0,0,z),[(-.134,.043,.039),(-.113,.049,.043),(-.091,.045,.033),(-.067,.05,.031),(-.041,.055,.028),(-.017,.055,.024),(.003,.051,.022),(.018,.046,.017)],wool,22)
    p.orb((0,-.037,z-.014),(.052,.057,.018),palm,16,8)
    for j in range(4):
        x=(j-1.5)*.026
        path=[];stitch=[]
        for i in range(16):
            a=-.218+(3.755-.097*abs(1.423-j))*i/15.
            q=V((x+sin(a)*.0017*(1.5-j),(r+.011)*sin(a),(r+.011)*cos(a)))
            path.append(q)
            stitch.append(q+V((.004,.012*sin(a),.012*cos(a))))
        p.line(path,.0137,wool,10)
        p.line(stitch,.001,seam,4)
        p.orb(path[-1],(.0135,.0136,.012),wool,10,6)
    thumb=[(-.034,-.077,z-.004),(-.053,-.057,z-.022),(-.062,-.045,.014),(-.058,-r-.012,-.007),(-.044,-r+.008,-.029),(-.029,-r+.021,-.039)]
    p.line(thumb,.0184,wool,12)
    p.orb(thumb[-1],(.018,.018,.017),wool,12,7)
    for j in range(3):
        p.line([((j-1)*.015,-.089,z+.032),((j-1)*.021,-.056,z+.029),((j-1)*.024,-.016,z+.021)],.0017,seam,6)
    p.finish()
grasp("PhoneGrasp",.031)
grasp("TeaGrasp",.019)
p=Mesh("ParkaArm")
p.lathe((0,0,0),[(-1.,.112,.119),(-.82,.118,.123),(-.75,.119,.108),(-.621,.101,.117),(-.586,.109,.106,-.007,.008),(-.503,.091,.092),(-.429,.088,.087),(-.351,.079,.084),(-.311,.088,.076,-.004,.007),(-.282,.079,.078),(-.231,.082,.082),(-.141,.076,.071),(-.126,.077,.071),(-.114,.078,.073),(-.091,.074,.068),(-.087,.058,.053)],sleeve,22)
p.lathe((0,0,0),[(-.135,.059,.058),(-.089,.062,.061),(-.05,.059,.054),(-.02,.054,.047),(.027,.051,.044),(.044,.045,.039)],texture,22)
for j in range(42):
    a=tau*j/42
    p.line([(.062*cos(a),-.096,.057*sin(a)),(.052*cos(a),.022,.044*sin(a))],.0021,palm,5)
p.finish()
# Thumb and index touch the edge of a 36 mm token. Origin is its centre.
p=Mesh("Pinch")
p.lathe((.069,0,.026),[(-.189,.048,.042),(-.157,.05,.043),(-.134,.05,.039),(-.111,.055,.034),(-.093,.055,.033),(-.072,.047,.03),(-.056,.036,.027),(-.05,.027,.014)],wool,22)
p.orb((.056,-.103,.015),(.046,.044,.023),palm,19,9)
for i in range(3):
    x=.063+.021*i
    path=[(x,-.093,.037),(x+.002,-.059-i*.004,.027),(x+.003,-.049-i*.004,.009),(x+.004,-.06-i*.004,-.008),(x,-.083,-.016)]
    p.line(path,.012,wool,10)
    p.orb(path[-1],(.013,.014,.013),wool,10,7)
    p.line([V(u)+V((.001,.008,.007)) for u in path[:3]],.0012,seam,4)
index=[(.042,-.084,.034),(.036,-.052,.022),(.032,-.032,-.003),(.023,-.01,-.013),(.012,.002,-.015)]
thumb=[(.03,-.122,.023),(.012,-.093,.035),(.001,-.059,.028),(.001,-.037,.024),(.003,-.018,.017)]
for points,r in [(index,.013),(thumb,.017)]:
    p.line(points,r,wool,11)
    p.orb(points[-1],(r,r,r),wool,11,7)
    p.line([V(u)+V((-.008,0,.01)) for u in points],.0012,seam,4)
p.finish()
import cord
cord.items()
export("reach")
