"""Sculpted winter neighbours, separate stepped bone pivots for Godot's IK-free gait."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from forge import *
import tailor
start(85613)
rr=random.uniform
skin='skin/edbc98';shoe='leather/382e26';dark='cloth/282129'
color=['cloth/655846','cloth/823a3a','cloth/2a5051','cloth/513947']
trim=['cloth/332f29','cloth/bebd90','cloth/884438','cloth/947982']
trouser=['cloth/34313a','cloth/27272d','cloth/3d515f','cloth/423a3a']
hats=['wool/4c413a','cloth/492e1c','wool/343442','wool/968b80']
def sculpt(k):
    p=Mesh('Head'+str(k))
    s=1.012 if k in [1,3] else 1.06
    facewidth=[.082,.076,.081,.077][k]
    # Normalized front projection corresponding to each quadrant of the source plate.
    data=[
        (.505,.452,.938,.328),
        (.501,.469,.938,.298),
        (.514,.454,.942,.293),
        (.502,.469,.943,.294)][k]
    ux,ey,chin,dw=data
    table=[(-.11,.19,.034,.035),(-.105,.39,.046,.033),(-.092,.68,.061,.021),
           (-.074,.819,.071,.014),(-.052,.892,.082,.012),(-.034,.958,.085,.008),(-.014,.997,.089,.004),
           (.002,.985,.091,0),(.021,.971,.095,0),(.041,.973,.101,-.001),(.068,.962,.1,-.004),
           (.084,.884,.087,-.006),(.101,.756,.072,-.008),(.117,.456,.047,-.012),(.125,.13,.011,-.017)]
    shell=[]
    def smooth(x,y,xc,yc,dx,dy):
        return math.exp(-((x-xc)/dx)**2-((y-yc)/dy)**2)
    for j in range(53):
        v=-.11+.235*j/52
        ii=next(i for i in range(1,len(table)) if table[i][0]>=v-.00001)
        w=(v-table[ii-1][0])/(table[ii][0]-table[ii-1][0])
        r,depth,forward=[table[ii-1][i]*(1-w)+table[ii][i]*w for i in range(1,4)]
        ring=[]
        for i in range(64):
            a=tau*(i/64-.5)
            x=facewidth*r*sin(a)
            z=depth*cos(a)+forward
            if cos(a)>0:
                # Malar and orbital relief, brow, bridge, nares, philtrum, lip bow and chin
                q=abs(x)
                offset=.009*smooth(q,v,.04,-.017,.017,.02)-.006*smooth(q,v,.032,.008,.018,.012)
                offset+=.007*smooth(q,v,.036,.027,.022,.008)
                offset+=.014*smooth(q,v,0,-.01,.009,.026)+.019*smooth(q,v,0,-.031,.012,.011)
                offset+=.008*smooth(q,v,.012,-.035,.007,.006)-.006*smooth(q,v,.008,-.04,.006,.003)
                offset+=.004*smooth(q,v,.007,-.052,.011,.004)+.005*smooth(q,v,.0,-.061,.018,.004)
                offset+=.010*smooth(q,v,.0,-.084,.022,.013)+.004*smooth(q,v,.0,-.063,.032,.02)
                z+=offset
            t=ey-(v-.005)*(chin-ey)/.115
            uu=ux+dw*(x/facewidth)
            if cos(a)<.1:uu=ux+math.copysign(min(abs(uu-ux),.241),x)
            t=max(.047,min(.928,t))
            uv=((k%2+uu)*.5,1-(k//2+t)*.5)
            ring.append(((x*s,v*s,z*s),uv))
        shell.append(ring)
    for j in range(len(shell)-1):
        for i in range(64):
            v=[shell[j][i],shell[j][(i+1)%64],shell[j+1][(i+1)%64],shell[j+1][i]]
            x=cos(tau*(i/64-.5))
            m='portraits' if x>-.17 else hats[k]
            p.face([pt for pt,uv in v],m,uv=[uv for pt,uv in v],smooth=True)
    for sign in [-1,1]:
        p.orb((sign*facewidth*.98,-.012,0),(.015,.031,.019),skin,10,7,rot(x=11))
        p.orb((sign*facewidth*1.098,-.015,.007),(.005,.015,.011),'skin/c99771',8,5)
    if k==0:
        p.lathe((0,0,0),[(.048,.091,.109),(.058,.107,.118),(.132,.103,.117),(.151,.081,.091)],hats[k],19)
        p.orb((0,.086,.079),(.104,.047,.05),trim[0],17,8)
        for sg in [-1,1]:p.orb((.093*sg,.027,-.021),(.024,.096,.087),hats[k],12,6)
    if k==2:
        # The folds, the cream stripe and the turned rim are one skin, avoiding coplanar caps.
        ribs=['rib/343444','rib/354c5d','rib/a69f82','rib/293643','rib/a08258']
        levels=[(.051,.086,.102,3),(.044,.094,.105,3),(.043,.097,.109,1),(.048,.099,.112,1),
                (.052,.099,.113,2),(.054,.099,.113,1),(.065,.099,.114,1),(.067,.098,.114,2),
                (.074,.098,.114,2),(.076,.097,.114,1),(.084,.096,.112,1),(.088,.094,.111,1),
                (.09,.091,.108,3),(.089,.089,.105,3),(.094,.089,.103,0),(.103,.087,.101,0),
                (.126,.077,.096,0),(.145,.055,.071,0),(.154,.041,.046,0),(.158,.024,.026,0),(.16,.003,.004,0)]
        prev=None
        n=144
        for j,(y,w,d,mat) in enumerate(levels):
            row=[]
            for i in range(n):
                a=tau*i/n
                h=(y-.072)*13.2
                g=.00124*cos(a*72.) if 1<j<12 else (.0025*sin(a*7.+y*4.9)+.0017*cos(a*11.-y*22.))*max(0.,min(h*2.7,1.))*(1. if j<19 else .18)
                q=.004*sin(a*3+1.23)+.0023*cos(a*6.)+.0036*cos(a)
                zshift=-.034*max(0.,(y-.091)*14.4)+.006*sin(a)
                row.append(((w+g)*cos(a),y+q+.007*sin(a),(d+g)*sin(a)+zshift))
            if prev:
                for i in range(n):
                    l=(i+1)%n
                    uv=[(i/n*1.35,levels[j-1][0]*2.32),(i/n*1.35,y*2.32),((i+1)/n*1.35,y*2.32),((i+1)/n*1.35,levels[j-1][0]*2.32)]
                    p.face([prev[i],row[i],row[l],prev[l]],ribs[mat],uv=uv,fac=.91 if i%2 else .995,smooth=True)
            prev=row
        p.face(prev,ribs[0],(0,1,0))
    if k==1:
        p.orb((0,.064,-.041),(.09,.079,.088),hats[k],16,8)
        p.orb((.005,.04,-.118),(.06,.059,.057),hats[k],14,7)
        for s1 in [-1,1]:
            p.orb((.064*s1,.069,.023),(.033,.063,.057),hats[k],13,7,rot(z=s1*19))
            p.orb((.034*s1,.087,.06),(.052,.035,.041),hats[k],12,6,rot(z=s1*22))
            p.orb((.082*s1,-.034,.014),(.005,.006,.005),'metal/d8ad6c',8,4)
    if k==3:
        p.orb((0,.069,-.034),(.095,.071,.103),hats[k],15,8)
        for s1 in [-1,1]:
            p.orb((.085*s1,-.003,-.021),(.024,.118,.092),hats[k],12,7,rot(z=s1*11))
            p.orb((.079*s1,-.092,.044),(.019,.089,.037),hats[k],12,7,rot(z=-s1*49))
    obj=p.finish(where=(k*1.3,1.614,0))
    base=obj.shape_key_add(name="Basis")
    jaw=obj.shape_key_add(name="Speech")
    for v in jaw.data:
        x,z,y=v.co
        w=smooth(x,y,0,-.078,.043,.027)*max(0.,min(1.,(-z-.036)/.038))
        v.co.z-=w*.007
        v.co.y+=w*.0016
def body(k):
    p=Mesh("Torso"+str(k));B=p.box;T=p.tube
    coat=color[k];edge=trim[k]
    tailor.jacket(p,k,coat,edge,skin)
    p.finish(where=(k*1.3,.91,0))
    p=Mesh("Sleeve"+str(k))
    tailor.sleeve(p,k,coat,edge)
    p.finish(where=(k*1.3+.216,1.411,0))
    p=Mesh("Cuff"+str(k))
    tailor.forearm(p,k,coat,edge,skin)
    p.finish(where=(k*1.3+.216,1.106,0))
    p=Mesh("Trouser"+str(k))
    tailor.trousers(p,k,trouser[k])
    p.finish(where=(k*1.3+.104,.91,0))
    p=Mesh("Shin"+str(k))
    tailor.shin(p,k,trouser[k],shoe)
    p.finish(where=(k*1.3+.104,.47,0))
def accessories():
    p=Mesh("Bag")
    p.lathe((0,0,0),[(-.466,.119,.132),(-.432,.162,.151),(-.166,.148,.123),(-.123,.135,.096)],'fabric/faf2ca',12)
    for j in [-1,1]:
        p.line([(-.083,-.19,j*.077),(-.045,.014,0),(.041,.014,0),(.096,-.165,.069*j)],.015,'cloth/b98061')
    p.finish(where=(5.5,.797,.0))
    import companion
    companion.make()
    p=Mesh('RightHand')
    p.lathe((0,0,0),[(-.37,.112),(-.194,.088),(-.107,.091),(-.048,.077),(0,.076)],'cloth/394740',14)
    p.lathe((0,0,0),[(-.049,.076),(.023,.067),(.058,.059)],'cloth/706e64',14)
    p.orb((0,.105,0),(.064,.084,.039),'cloth/57483a',16,9)
    for i in range(4):
        p.orb(((i-1.5)*.03,.178-abs(i-1)*.01,-.008),(.018,.066-abs(i-1)*.01,.019),'cloth/5d5042',11,6,rot(x=-18))
    p.orb((-.061,.121,-.021),(.026,.064,.026),'cloth/584939',11,7,rot(x=-33,z=29))
    p.finish(where=(6.3,1.,0))
for k in range(4):sculpt(k);body(k)
accessories()
export('people')
