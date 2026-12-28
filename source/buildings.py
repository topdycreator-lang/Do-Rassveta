import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
start(1972)
white='metal/e3e1d6';black='metal/323637';slate='metal/4f686d'
def panel_mod(index,detail,inside=False):
    p=Mesh(('OpenBay' if inside else 'Bay' if detail else 'FarBay')+str(index))
    B=p.box
    isbrick=index in [2,3]; color='brick' if isbrick else ('weather/f3e8cd' if index==0 else 'weather/dce3e6' if index==1 else 'weather/eed4bf')
    for j in range(4):
        x=(j-1.5)*3
        frame=random.choice(['joinery/f6eccc','joinery/c5ded7','metal/d9d3c6','joinery/bcb0a1','joinery/e6dabd'])
        balcony=index in (1,3,4) and (j in ([1,2] if index!=4 else [0,3]))
        w=1.77 if j in (0,3) else 1.52
        bottom=.94 if not balcony else .27
        ht=2.4-bottom
        mid=(2.4+bottom)/2
        wall=3.0 if isbrick else 2.974;full=3.0 if isbrick else 2.97
        if detail:
            pad=(wall-w)/2
            for s in (-1,1):
                B((x+s*(w+pad)*.5,1.5,-.135),(pad,full,.27),color,skip=[-3])
            B((x,bottom/2+.006,-.135),(w,bottom-.012,.27),color,skip=[-3,1,-1])
            B((x,2.69,-.135),(w,.58,.27),color,skip=[-3,1,-1])
            if not isbrick and not (inside and j==0):
                B((x,1.5,-.28),(3.01,3.01,.02),'panel/686967',skip=[1,-1,2,-2])
            if not (inside and j==0):
                B((x,mid,-.182),(w,ht,.042),black,skip=[1,-1,2,-2])
                p.quad((x,mid,-.154),w-.054,ht-.045,'windows',rectuv(random.randrange(4),random.randrange(4)))
            else:
                for side in [-1,1]:
                    B((x+side*1.22,1.5,-.28),(.565,3.006,.02),'panel/787367')
                B((x,.44,-.28),(2.1,.88,.027),'panel/706e70')
                B((x,2.72,-.28),(2.1,.56,.027),'panel/706e70')
            if inside and j==0:
                p.quad((x,mid,-.16),w-.04,ht-.04,'frost')
            offset=w*(.166 if j%2 else -.166)
            for dx in [-w/2+.036,offset,w/2-.036]:
                B((x+dx,mid,-.116),(.077,ht,.091),frame,skip=[2,-2,-3])
            for y in [bottom+.035,2.355]:
                B((x,y,-.12),(w,.07,.09),frame,skip=[1,-1,-3])
            if (j+index)%3!=1:
                B((x+offset*2,2.05,-.118),(w*.34,.06,.085),frame,skip=[-3])
            if w>1.7:
                B((x-offset,mid,-.115),(.05,ht,.08),frame,skip=[-3])
            B((x,bottom-.033,-.014),(w+.1,.081,.31),'metal/adb4ab')
            B((x,bottom+.017,.04),(w+.08,.043,.187),'snow',.012)
            if False:
                for i in range(j+2):
                    u=x-w/2+random.uniform(0,.28)
                    h=random.uniform(.18,.73)
                    p.face([(u,bottom-.06,.002),(u+.055,bottom-.06,.002),(u+.02,bottom-h,.002)],'panel/aea498',(0,0,1))
        else:
            B((x,1.5,-.14),(wall,full,.25),color,skip=[1,-1,2,-2,-3])
            p.quad((x,mid,.002),w+.02,ht,frame)
            p.quad((x,mid,.018),w-.1,ht-.12,'windows',rectuv(random.randrange(4),random.randrange(4)))
            p.quad((x+w*.16,mid,.03),.076,ht,frame)
        if balcony:
            hue=['oxidized/8cb5b1','oxidized/c1c1ab','joinery/ae8a6b','oxidized/96857a','oxidized/8aa7bb'][(j+index)%5]
            B((x,.19,.545),(2.77,.156,1.12),'aged/d9d4ca')
            B((x,.69,1.076),(2.69,.87,.084),hue)
            B((x,1.14,1.08),(2.77,.06,.113),black)
            for s in [-1,1]:
                B((x+s*1.31,.69,.542),(.078,.874,1.09),hue)
            if detail:
                for t in range(random.randint(4,10)):
                    dx=random.uniform(-1.27,1.27)
                    points=[]
                    for e in range(7):
                        a=e*tau/7
                        points.append((x+dx+cos(a)*random.uniform(.017,.122),.143+sin(a)*random.uniform(.018,.048),1.107))
                    p.face(points,'aged/785d4e',(0,0,1))
                for rod in range(2):
                    dx=random.uniform(-1.28,.94)
                    p.tube((x+dx,.12,1.107),(x+dx+.27,.131,1.108),.008,'iron/79554b',5)
                for d in range(-7,8):
                    B((x+d*.176,.704,1.129),(.021,.82,.012),'oxidized/b4afa3',skip=[-3,-2,2])
                B((x,1.184,1.081),(2.73,.045,.1),'snow')
                for q in range(-4,5):B((x+q*.308,.69,1.126),(.025,.855,.043),black,skip=[-2,2,-3])
                B((x,.298,.53),(2.53,.091,.97),'snow')
            if (index+j)%3:
                for i in range(4):
                    px=x+(i-1.5)*.668
                    p.quad((px,2,1.077),.674,1.68,'glass/506376' if j%2 else 'glass/4b5158')
                    if detail:B((px-.321,2,1.09),(.047,1.73,.09),frame)
                B((x,2.84,1.085),(2.72,.081,.07),frame)
                for s in [-1,1]:
                    B((x+s*1.31,2,.537),(.061,1.72,1.077),'glass/49545b')
                    B((x+s*1.32,2,1.09),(.074,1.74,.1),frame)
    p.finish(where=((index%3)*13,index//3*3.4,-6 if inside else 0 if detail else 6))
for n in range(5):
    panel_mod(n,True);panel_mod(n,False)
p=Mesh('Rainpipe')
p.tube((0,.74,.17),(0,15.1,.17),.084,'oxidized/a0957d')
p.line([(0,.75,.17),(0,.37,.23),(0,.18,.46)],.084,'oxidized/a0957d')
for i in range(8):
    p.tube((0,i*1.92+1,.17),(0,i*1.92+1.07,.17),.095,black)
    p.box((0,i*1.92+1.05,.06),(.28,.07,.15),black)
p.finish(where=(-10,0,0))
p=Mesh('Cooler')
p.box((0,0,.22),(.78,.53,.36),white,.018)
p.tube((-.123,0,.395),(-.123,0,.41),.197,black,20)
for i in range(11):p.box((-.12,(i-5)*.036,.419),(.394,.012,.02),white)
for s in [-1,1]:p.box((s*.27,-.3,.2),(.057,.06,.45),black)
p.box((0,.28,.215),(.79,.059,.35),'snow',.02)
p.finish(where=(-12,1,0))
p=Mesh('Roof')
for x in range(-4,6,3):
    p.box((x,.31,-4),(1.28,1.29,1.06),'brick')
    p.box((x,1,-4),(1.51,.17,1.22),'panel')
    p.box((x,1.106,-4),(1.53,.099,1.23),'snow')
p.box((0,.18,-6),(12,.315,12.35),'panel/b9aea4')
p.box((0,.384,-6),(12,.13,12.39),'snow')
for k in range(7):p.box((-6+k*2,.665,-.14),(.033,.65,.05),black)
p.box((0,.934,-.14),(12,.044,.05),black);p.box((0,.97,-.14),(12,.025,.049),'snow')
p.tube((2,.43,-1.87),(2,3.25,-1.87),.033,black)
for k in range(3):
    p.tube((1.15,3-k*.235,-1.87),(2.85,3-k*.235,-1.87),.016,black,5)
p.finish(where=(0,10,0))
p=Mesh('Endwall')
for x in [-4.5,-1.5,1.5,4.5]:
    p.box((x,1.5,-.13),(2.967,2.971,.257),'panel/d9d5cf')
    p.box((x,1.5,-.27),(3,3,.04),'panel/746b62')
p.finish(where=(36,0,0))
p=Mesh('DoorBay')
p.box((0,1.47,-.14),(2.978,2.96,.28),'brick')
p.box((0,1.17,.055),(1.71,2.32,.18),black)
p.box((0,1.12,.14),(1.14,2.205,.081),'oxidized/466a65',.035)
for h in (.59,1.1,1.58,1.99):
    p.box((0,h,.187),(1.1,.027,.014),'iron/2b3836')
p.quad((-.24,1.653,.201),.228,.316,'signs',signuv('ad'),rot(z=3))
p.quad((.19,1.471,.205),.201,.288,'signs',signuv('ad2'),rot(z=-6))
p.box((-.385,1.25,.217),(.041,.35,.08),white,.01)
p.box((0,2.53,.76),(3,.165,1.68),'panel',.03)
p.box((0,2.643,.76),(3,.085,1.68),'snow',.03)
p.box((0,2.394,.43),(.435,.102,.22),'lamp/ffcd8c',.045)
p.quad((1.15,1.5,.018),.43,.605,'signs',signuv('ad2'))
p.finish(where=(29,0,0))
for n in range(4):panel_mod(n,True,True)
p=Mesh('RoomShade')
p.quad((0,1.67,-.182),1.806,1.48,'lit_window/ffba76',rectuv(1,1))
p.finish(where=(19,0,8))
for k in range(3):
    p=Mesh('Decay'+str(k))
    B=p.box
    B((0,.194,.021),(12,.378,.082),'aged/676256')
    B((0,.427,.017),(12,.096,.07),'aged/978773')
    for i in range(4):
        x=-4.5+3*i
        B((x,.217,.074),(.67,.257,.074),'oxidized/554c3b')
        B((x,.226,.122),(.612,.182,.031),'metal/201e1c')
        for u in range(7):B((x-.238+.08*u,.226,.141),(.021,.193,.019),'iron/76716b')
    for j in range(2 if k==0 else 1):
        pts=[]
        for t in range(17):
            x=t/16
            y=2.861-math.sin(x*pi)*(.29+.175*j+.18*k)
            pts.append((-6+x*12,y,.135+math.sin(x*14)*.046))
        p.line(pts,.016,'metal/292727',6)
    for x in (-5.88,-.08,5.88):
        B((x,2.712,.091),(.095,.46,.083),'iron/68665b')
        for j in range(2):B((x,2.62+j*.21,.165),(.111,.039,.075),'iron/4e463d')
    if k==2:
        B((-.27,1.58,.091),(.392,.627,.19),'oxidized/80877d',.013)
        p.tube((-.29,1.83,.083),(-.29,2.68,.083),.027,'metal/353333')
        B((-.27,1.63,.194),(.29,.072,.021),'iron/6c6f6a')
    p.finish(where=(12*k,0,16))
export('blocks')
