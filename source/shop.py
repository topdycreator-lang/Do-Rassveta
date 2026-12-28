"""The grocery on Sirenevaya. Door pivots are on their hinges at floor level."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(189)
rr=random.uniform
ivory='metal/e7deba';brass='metal/e0ac52';green='oxidized/577971';galv='metal/bdc3bd';dark='metal/282829';oak='wood/c99265';red='oxidized/b83e24'
def label(p,t,c,w,h,a=0):p.quad(c,w,h,'labels',rectuv(t%8,t//8,8,8),rot(y=a))
def printsign(p,t,c,w,h,yaw=0,lit=False,roll=0):p.quad(c,w,h,'lit_signs' if lit else 'signs',signuv(t),rot(y=yaw,z=roll))
def store():
    p=Mesh('Market');B=p.box
    B((0,-.064,0),(19,.177,10),'tile')
    B((0,3.576,0),(19.55,.36,10.69),'aged')
    B((0,3.39,0),(18.8,.065,9.817),'render/c6c5b5')
    B((0,3.211,4.96),(19.241,.641,.67),'oxidized/535e5a',.017)
    B((0,3.232,5.3),(18.76,.527,.077),'oxidized/8f4237',.025)
    B((0,3.877,0),(19.56,.311,10.74),'snow',.13)
    B((0,3.028,5.484),(19.74,.167,1.09),green,.056)
    B((0,3.151,5.684),(19.65,.112,.741),'snow',.049)
    printsign(p,'shop',(0,3.568,5.59),6.181,.87,lit=True)
    B((0,3.59,5.553),(6.29,.982,.064),red,.028)
    B((0,4.102,5.561),(6.29,.083,.158),'snow',.033)
    B((0,1.7,-4.9),(19,3.42,.207),'brick')
    B((0,1.699,-4.761),(18.824,3.37,.09),'render')
    for s in [-1,1]:
        B((s*9.387,1.74,0),(.225,3.47,10.075),'brick')
        B((s*9.239,1.699,0),(.083,3.38,9.78),'render')
        B((s*9.183,.676,0),(.071,1.274,9.91),'ceramic')
        B((s*5.071,.408,4.93),(8.871,.785,.235),'brick')
        B((s*5.048,.827,4.937),(8.84,.136,.419),'aged',.027)
        B((s*5.038,.905,5.049),(8.856,.059,.185),'snow',.027)
        for i in range(5):
            x=s*(.691+i*2.169)
            B((x,1.923,4.92),(.148,2.189,.252),'joinery/cfd3b4',.011)
            if i==4:continue
            x+=s*1.0845
            p.quad((x,1.898,4.956),2.063,2.027,'storeglass')
            B((x,2.44,4.94),(2.072,.077,.144),'joinery/cec9a8')
            B((x,2.685,4.94),(.065,.451,.144),'joinery/c4c6a8')
            if i!=2:
                printsign(p,['ny','event','ad','ny'][i],(x+.33*s,1.829,4.989),.447,.631,roll=rr(-10,10))
            for r in range(4):
                u=x+s*(r-1.5)*.397
                t=rr(.058,.156)
                B((u,2.863-t/2,4.975),(.003,t,.005),ivory)
                p.orb((u,2.839-t,4.98),(.049,.053,.049),['glow/f39541',ivory,'glow/bf3333','metal/62a198'][r],10,6)
    B((0,2.669,4.927),(1.329,.467,.176),'joinery/dad2ab',.021)
    printsign(p,'times',(0,2.685,5.027),1.183,.299)
    B((0,2.979,5.675),(2.368,.145,1.43),green,.036)
    B((0,3.091,5.722),(2.407,.116,1.32),'snow',.045)
    B((0,2.865,5.71),(.811,.089,.137),'lamp/ffebb4',.019)
    for i in [-1,1]:
        B((i*1.048,.621,5.521),(.072,1.24,.071),green,.026)
        p.tube((i*1.048,1.189,5.101),(i*1.048,1.189,5.876),.046,green)
    # Back and side wall enamel aisle signs
    for i,t in enumerate(['bakery','groceries','milk']):
        B((-6+i*6,2.665,-4.682),(3.064,.516,.055),green,.023)
        printsign(p,t,(-6+i*6,2.657,-4.636),3.017,.46,lit=True)
    for x in [-6,-2,2,6]:
        for z in [-2.53,1.95]:
            B((x,3.277,z),(2.061,.17,.476),galv,.026)
            for d in [-1,1]:
                B((x,3.171,z+d*.098),(1.986,.059,.063),'lamp/fff0d6' if (x!=-6 or z<0) else ivory,.017)
    # Cast sections, supply pipes, compressor stops and hangers.
    for x in [-5.34,5.34]:
        for i in range(23):
            xx=x+(i-11)*.084
            B((xx,.444,4.598),(.064,.612,.123),'enamel/d2cab8',.027)
            B((xx,.445,4.536),(.039,.491,.02),'enamel/bbb5a7',.009)
        for y in [.645,.211]:
            p.tube((x-2.97,y,4.591),(x+2.97,y,4.591),.024,ivory)
            for s in [-1,1]:
                a=x+2.97*s
                p.line([(a,y,4.591),(a+.049*s,y,4.592),(a+.074*s,y,4.624),(a+.074*s,y,4.875)],.024,ivory,9)
                p.tube((a+.074*s,y,4.773),(a+.074*s,y,4.833),.055,galv,10)
                p.tube((x+s*.972,y,4.591),(x+s*1.058,y,4.591),.039,galv,6)
                for k in [.73,1.87,2.7]:
                    B((x+s*k,y,4.701),(.045,.044,.252),galv,.006)
                    B((x+s*k,y,4.591),(.083,.081,.069),'enamel/c7c4a4',.016)
        # A square valve stem, bronze handwheel, years of whitewash.
        u=x+1.156*(1 if x>0 else -1)
        p.tube((u,.642,4.591),(u,.729,4.591),.019,brass,8)
        p.tube((u,.711,4.591),(u,.738,4.591),.059,red,9)
    p.finish(where=(0,0,0))
def door():
    p=Mesh('ShopDoor');B=p.box
    for x in [.069,1.16]:B((x,1.217,0),(.116,2.432,.096),'joinery/adb39d',.009)
    B((.619,2.361,0),(1.153,.126,.091),'joinery/adb39d')
    B((.619,.422,0),(1.153,.834,.091),'oxidized/5e776f')
    B((.619,1.562,0),(1.026,1.466,.012),'clear')
    for k in range(2):
        P=1-2*k
        p.line([(1.159,.899,.036*P),(1.158,.963,.168*P),(1.158,1.344,.168*P),(1.158,1.382,.036*P)],.023,galv,10)
    printsign(p,'ny',(.411,1.839,.019),.296,.432,roll=5)
    p.finish(where=(0,0,8))
def curved_label(p,x,y,z,n,r,h):
    u,v,w,t=rectuv(n%8,n//8,8,8)
    for i in range(6):
        a,b=i/6,(i+1)/6
        f,g=(a-.5)*2.77,(b-.5)*2.77
        p1=V((x+r*sin(f),y-h*.5,z+r*cos(f)))
        p2=V((x+r*sin(g),y-h*.5,z+r*cos(g)))
        offset=V((0,h,0))
        p.face([p1,p2,p2+offset,p1+offset],'labels',uv=[(u+w*a,1-v-t),(u+w*b,1-v-t),(u+w*b,1-v),(u+w*a,1-v)],smooth=True)
def make_pack(p,x,y,z,n,w=.151,h=.233,mat=ivory):
    if n in [16,17,18]:
        p.lathe((x,y,z),[(0,.054),(.016,.061),(.219,.061),(.246,.046),(.268,.024),(.301,.019)],['metal/453520','metal/808533','metal/582025'][n-16],12)
        p.tube((x,y+.301,z),(x,y+.321,z),.023,galv,10)
        curved_label(p,x,y+.132,z,n,.063,.133)
    elif 19<=n<=23:
        p.tube((x,y,z),(x,y+.149,z),.075,galv,13)
        for d in [0,.143]:p.tube((x,y+d,z),(x,y+.007+d,z),.077,galv,13)
        curved_label(p,x,y+.073,z,n,.078,.117)
    elif n in [3,4,10]:
        p.box((x,y+.118,z),(w,.236,.127),'paper',.003)
        label(p,n,(x,y+.12,z+.0638),w*.979,.23)
        for s in [-1,1]:
            p.face([(x-w*.5,y+.236,z+s*.0635),(x+w*.5,y+.236,z+s*.0635),(x+w*.5,y+.287,z),(x-w*.5,y+.287,z)],'paper/e7e1d3',(0,1,s))
            p.face([(x+s*w*.5,y+.236,z+.0635),(x+s*w*.5,y+.236,z-.0635),(x+s*w*.5,y+.287,z)],'paper/d9d4c1',(s,0,0))
        p.box((x,y+.295,z),(w,.018,.006),'paper')
    else:
        p.box((x,y+h*.5,z),(w,h,.122),mat,.004)
        label(p,n,(x,y+h*.5,z+.0615),w*.968,h*.942)
def shelving(k):
    p=Mesh('Shelf'+str(k));B=p.box
    for s in [-1,1]:
        B((1.173*s,1.156,.0),(.081,2.324,.56),'wood/c38e6f',.012)
        B((.579*s,1.174,.235),(.042,2.321,.042),green)
    B((0,1.168,-.249),(2.328,2.242,.036),'wood/be8b68')
    B((0,.17,.0),(2.321,.324,.496),green,.014)
    for j in range(6):
        y=.332+.383*j
        B((0,y,0),(2.301,.046,.59),'wood/dfbd99',.008)
        B((0,y,.288),(2.277,.064,.027),ivory)
        if j==5:break
        for i in range(3):
            n=[[5,13,12,2,7],[11,7,9,8,10],[16,18,17,23,17],[4,19,5,3,4],[14,15,21,20,22]][k][j]
            if k==0 and j in [2,3]:n=[2,0,1][i]
            if k==1:n=6+(n+i)%6
            if k==4:n=[14,15,20,21,22,23][(i+j)%6]
            x=(i-1)*.747
            columns=4 if n in [0,1,2] else random.choice([2,3,4])
            for l in range(columns):
                if random.random()<.115 and (j!=3 or k>0):continue
                u=x+(l-1.5)*.173
                if k==0 and j==3 and i==1 and l==2:
                    B((u,y+.145,-.088),(.157,.244,.114),'paper/b8482f')
                    continue
                make_pack(p,u,y+.023,rr(.054,.145),n,.157,.242+(.056 if n in [3,4,6,10] else 0))
                if l!=0 and random.random()<.36:
                    B((u,y+.139,-.086),(.156,.232,.125),'paper')
            B((x,y,.305),(.196,.069,.006),'paper')
            p.quad((x,y,.3085),.176,.065,'price',rectuv(n%4,n//4,4,8))
    p.finish(where=(3*k-8,0,12))
def counter():
    p=Mesh('Register');B=p.box
    B((0,.447,0),(1.02,.883,4.766),'wood/ebc283',.026)
    for i in range(5):
        z=(i-2)*.937
        B((-.521,.459,z),(.062,.749,.856),'wood/d9b28d')
        B((-.558,.446,z),(.047,.679,.785),'wood/a98464')
    B((0,.936,0),(1.161,.127,4.947),'metal/cecbb7',.024)
    B((0,1.076,-.93),(.617,.154,.657),ivory,.035)
    B((.029,1.219,-.93),(.59,.274,.632),'metal/d3cec2',.042,rot(z=-7))
    B((-.197,1.393,-1.061),(.117,.132,.392),dark,.018)
    for i in range(5):B((-.26,1.396,-1.197+i*.065),(.013,.051,.037),'glow/74c984')
    for i in range(6):
        for j in range(5):
            B((.004+j*.053,1.374-.007*j,-1.147+i*.079),(.044,.044,.063),dark if j%3 else red,.006)
    # Platter, scale, column, pointer and weights
    B((.073,1.049,1.151),(.496,.099,.776),green,.014)
    B((-.164,1.207,1.151),(.102,.253,.199),green,.012)
    B((-.194,1.184,1.151),(.15,.193,.094),galv,.01)
    for x in [-.127,.254]:
        for z in [.84,1.468]:p.tube((x,.997,z),(x,1.018,z),.035,dark,8)
    for i in [-1,1]:
        B((.073,1.181,1.151+i*.273),(.084,.218,.073),galv)
        B((.073,1.294,1.151+i*.273),(.444,.041,.359),galv,.016)
    p.tube((-.274,1.416,1.151),(-.123,1.416,1.151),.187,green,20)
    p.tube((-.28,1.416,1.151),(-.269,1.416,1.151),.164,ivory,20)
    p.tube((-.279,1.416,1.151),(-.299,1.416,1.151),.021,dark,11)
    p.tube((-.291,1.416,1.151),(-.291,1.553,1.119),.006,red)
    for i in range(15):
        a=i*.42
        B((-.281,1.416+.136*cos(a),1.151+.136*sin(a)),(.006,.023,.008),dark,R=rot(x=math.degrees(a)))
    for j in range(7):
        x=-.102+j%2*.141+.011*sin(7.*j);z=.116+j//2*.141+.011*cos(5.*j)
        p.orb((x,1.057,z),(.069,.061,.068),'render/ff842d',13,8)
        p.tube((x,1.111,z),(x+.007,1.123,z),.014,'wood/3c591a',7,.006)
    B((-.312,1.013,.0),(.295,.03,.321),green,.013)
    B((.239,1.089,.317),(.184,.179,.322),'wood',.013)
    B((.234,1.192,.319),(.196,.035,.338),'paper',.008)
    p.finish(where=(2,0,8))
def bread():
    p=Mesh('Breads');B=p.box
    for i in range(4):
        y=.391+i*.496
        B((0,y,0),(2.492,.082,.808),'wood',.033,rot(x=13))
        B((0,y-.037,.391),(2.451,.157,.055),'wood',.009)
        for j in range(9):
            if random.random()<.15:continue
            x=(j-4)*.264
            p.orb((x,y+.136,.045),(.115,.11,.323),'render/f9b563' if i%2 else 'render/c78540',10,6,rot(x=12))
            if i%2:
                for k in range(3):
                    arc=[]
                    for q in range(7):
                        dx=(q-3)*.022;dz=(k-1)*.119-.23*dx
                        dy=.111*sqrt(max(.01,1-(dx/.115)**2-(dz/.323)**2))
                        arc.append(V((x,y+.136,.045))+rot(x=12)@V((dx,dy,dz)))
                    p.line(arc,.009,'render/ffc878',5)
    for s in [-1,1]:
        B((s*1.271,1.1,.0),(.073,2.217,.891),'wood',.022)
    p.finish(where=(6,0,8))
    for i in range(3):
        p=Mesh('Tea'+str(i));make_pack(p,0,0,0,i,.156,.204);p.finish(where=(i*.249,0,15))
store();door();counter();bread()
for k in range(5):shelving(k)
export('shop')
