"""Parametric cut pieces, curved pockets and ribbing for four sets of winter clothes."""
from forge import *
from math import exp,atan2,asin
r=random.uniform
chi='metal/a48e6e'
zipper='metal/a5957f'
soot='metal/302a26'
flap='leather/453026'
sew='cloth/987258'
chalk='cloth/ded0b3'
def sat(v):return max(0,min(1,v))
def at(rows,y):
    if y<=rows[0][0]:return rows[0][1:]
    for a,b in zip(rows,rows[1:]):
        if y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return tuple(i+(j-i)*t for i,j in zip(a[1:],b[1:]))
    return rows[-1][1:]
def patch(p,fn,m,nu=6,nv=6,normal=(0,0,1),tint=1.):
    # A laid-on panel is sampled from the underlying cloth surface.
    a=[]
    for j in range(nv+1):
        v=j/nv
        b=[]
        for i in range(nu+1):
            u=i/nu
            b.append(V(fn(u,v)))
            if i*j:
                p.face([a[i-1],a[i],b[i],b[i-1]],m,normal,smooth=True,fac=tint)
        a=b
def contour(p,fn,m,r=.002,steps=12,k=6):
    p.line([fn(i/steps) for i in range(steps+1)],r,m,k)
def jacket(p,k,coat,edge,skin):
    # Neck, shoulder, chest, waist and hem. Positive Z faces the viewer.
    bottom=[-.163,-.127,-.093,-.259][k]
    rows=[(bottom,.198,.136),(bottom+.013,.209,.154),(.033,.206,.159),(.145,.188,.142),(.195,.183,.139),(.261,.192,.15),(.329,.194,.157),(.416,.202,.149),(.464,.208,.126),(.48,.204,.118),(.507,.186,.109),(.531,.142,.093),(.548,.111,.084),(.561,.083,.073)]
    fw=[1.096,.854,1.,.959][k];fd=[1.19,.836,1.04,1.039][k]
    gathers=[(r(-pi,pi),r(bottom+.063,.43),r(.02,.07),r(-.236,.238),r(.004,.012)) for i in range(32)]
    def cut(a,y):
        w,d=at(rows,y)
        d*=fd;w*=fw
        hem=1-sat((bottom+.06-y)*32)
        scale=1.-.56*sat((y-.45)*11)
        # Diagonal folds bunch around the waistband and where the arms meet.
        g=(.004*sin(11*a+y*4.)+.0038*sin(18*a-y*7)+.0027*sin(23*a+5*y))
        g+=.0052*sin(52*y+4*sin(2*a))*(.62+.36*sin(3*a+5*y))
        for ac,cy,s,sl,h in gathers:
            da=abs(a-ac)
            if da>.663:continue
            u=(y-cy+sl*(a-ac))/s
            g+=h*(.62*exp(-u*u*1.223)-1.21*exp(-(u-.816)**2*4.8))*exp(-(da/.379)**2)
        s=g*scale
        q=sat((.488-y)*7)
        if k==2:s+=.0057*q*sin(y*37.24+.963*sin(a*3.2))
        if k==3:s+=.006*q*cos(a*13.481)
        x=-(w+s)*sin(a)
        z=(d+s)*cos(a)+.008*sin(y*6)-.012+.0125*sat((.342-y)*3.1)
        if cos(a)>0:z+=.009*exp(-((y-.329)/.103)**2)*cos(a)
        drift=.007*sin(a*3+1.93)+.004*sin(a*8.+y*4)
        return V((x,y+drift*(1-.51*hem),z))
    def front(x,y,delta=.0):
        w,d=at(rows,y)
        a=-asin(max(-.959,min(.959,x/(w*fw))))
        q=cut(a,y)
        return V((q.x,q.y,q.z+delta))
    n=48
    ys=sorted(set([z[0] for z in rows]+[bottom+(.527-bottom)*(j/29) for j in range(1,29)]+([.295,.307,.376,.39] if k==2 else [])))
    prev=None
    for j,y in enumerate(ys):
        ring=[cut(tau*(i/n-.5),y) for i in range(n)]
        ring.append(ring[0])
        if j==0:p.face(ring[:-1],coat,(0,-1,0),fac=.69)
        if j:
            mid=(y+ys[j-1])*.5
            m=coat
            if k==2:
                if .307<mid<.376:m='cloth/8a4536'
                elif .295<mid<.39:m='cloth/bfa574'
            for i in range(n):
                u0=i/n*1.482;u1=(i+1)/n*1.482
                v1=(y-bottom)*1.25;v0=(ys[j-1]-bottom)*1.25
                def tone(pt):return 1.-.28*sat((bottom+.147-pt.y)*7.)-.13*sat((pt.y-.426)*9.)
                p.face([prev[i],ring[i],ring[i+1],prev[i+1]],m,uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)],smooth=True,fac=tone)
        prev=ring
    p.face(prev[:-1],coat,(0,1,0))
    n=.837 if k in [1,3] else .956
    p.lathe((0,0,.008),[(.471,.079*n,.071),(.528,.067*n,.064),(.569,.061*n,.057),(.619,.056*n,.057),(.66,.057*n,.061),(.702,.062*n,.066)],skin,30,fac=lambda v:.745+.185*sat((v.y-.53)*10.))
    if k==1:
        p.lathe((0,0,.000),[(.508,.102,.107),(.542,.091,.09),(.556,.082,.081),(.571,.071,.074),(.578,.067,.068),(.579,.061,.064)],'rib/782f2f',26)
    for h in [bottom+.012,bottom+.025]:
        contour(p,lambda t:cut((t-.5)*tau,h),edge if h==bottom+.012 else coat,.0022,48)
    if k==1:
        # Ivory apron, stitched patch pocket, straps fixed to the bib.
        def apron(u,t):
            w=.216-.104*sat((t-.587)*5.31)
            y=-.188+.634*t
            x=(u-.5)*w*2
            q=front(x,y,.012)
            q.y=y-.009*cos(u*6)
            q.z=max(q.z,.083+.061*(1-(abs(u-.5)*2)**2))+.006*sin(29*u+t*4)
            q.x=x*(.869 if t<.69 else .927)
            return q
        patch(p,apron,'cloth/d0c7a6',22,18)
        for side in [0,1]:
            contour(p,lambda t:apron(side,t),chalk,.0032,21)
            s=side*2-1
            q=apron(side,.986)
            path=[q,V((s*.106,.468,.096)),V((s*.103,.502,.058)),V((s*.096,.548,.016)),V((s*.114,.535,-.046)),V((s*.116,.486,-.094)),V((s*.113,.417,-.127)),V((s*.107,.203,-.137))]
            for i in range(len(path)-1):
                a,b=path[i:i+2]
                w=V((.021,0,0))
                p.face([a-w,a+w,b+w,b-w],chalk,smooth=True)
                p.face([a-w,b-w,b+w,a+w],chalk,smooth=True)
            z=q.z+.005
            p.tube((q.x,q.y-.022,z-.015),(q.x,q.y-.022,z+.013),.008,zipper,8)
        patch(p,lambda u,v:apron(.172+.653*u,.23+.206*v)+V((0,0,.006)),chalk,12,5)
        for v in [.229,.414,.429]:
            contour(p,lambda t:apron(.172+.653*t,v)+V((0,0,.008)),sew,.0016,14)
        # A pin and a worn name tag.
        q=apron(.675,.894)
        p.box(q+V((.005,0,.007)),(.089,.043,.012),'paper',.004,rot(y=4,z=-4))
        for d in [0,.013]:p.box(q+V((0,.004-d,.013)),(.049+d,.003,.003),'cloth/605248')
        p.lathe((0,.543,.009),[(-.033,.107,.099),(.006,.091,.092),(.022,.082,.084)],coat,24)
        return
    seam='cloth/253731' if k==2 else 'leather/443326' if k==0 else 'cloth/44303c'
    # Curved double placket, hemmed and sewn on top of the zipper.
    flap_low=bottom+.035
    flap_top=.491
    def facing(u,t):
        y=flap_low+(flap_top-flap_low)*t
        x=(u-.5)*.056+.004
        return front(x,y,.011+.0037*sin(u*pi))
    patch(p,facing,coat,4,36)
    for side in [0,1]:
        contour(p,lambda t:facing(side,t),seam,.0027,37)
    for j in range(6):
        q=facing(.62,.066+j*.174)
        p.tube(q-V((0,0,.011)),q+V((0,0,.0036)),.011,soot,11)
        p.tube(q+V((0,0,.003)),q+V((0,0,.005)),.0071,chi,10)
    for s in [-1,1]:
        def pocket(u,v):
            x=s*(.058+.104*u)
            y=.016+.114*v+.045*u
            return front(x,y,.01+.008*sin(u*pi)*v)
        patch(p,pocket,coat,9,7)
        patch(p,lambda u,v:pocket(u,.809+.222*v)+V((0,0,.006)),edge if k!=2 else 'cloth/233e3e',9,3)
        contour(p,lambda t:pocket(t,.855)+V((0,0,.012)),seam,.0022,12)
        for side in [0,1]:contour(p,lambda t:pocket(side,t),seam,.0018,9)
        pt=pocket(.5,.91)
        p.tube(pt,pt+V((0,0,.012)),.007,chi,8)
    if k in [0,3]:
        # Wool roll collar, separate turned lapels.
        fleece='wool/92836c' if k==0 else 'wool/735766'
        for s in [-1,1]:
            def lapel(u,t):
                x=s*(.025+t*.121)
                y=.333+t*.157+.082*u
                q=front(x,y,.008)
                q.z=max(q.z,.096)+.021*sin(t*pi)+.026*sin(pi*u)
                return q
            patch(p,lapel,fleece,9,17)
            contour(p,lambda t:lapel(.019,t),seam,.0032,14)
        p.lathe((0,0,.003),[(.486,.174,.141),(.529,.169,.145),(.576,.141,.122),(.594,.109,.098),(.596,.098,.091)],fleece,29)
        if k==0:
            p.lathe((0,0,.007),[(.51,.114,.11),(.59,.104,.096),(.604,.093,.092),(.623,.083,.086),(.627,.073,.071)],'rib/575153',28)
    if k in [2,3]:
        weave='rib/86472f' if k==2 else 'rib/b59875'
        # Drape the two overlapping turns around the nape. Each loop has a different lifting edge.
        def roll(t,h,u):
            a=t*tau
            base=.508+.061*u
            r=.014*sin(a+.33+3.45*u)+.003*cos(a*3+1.25)+.004*sin(a*7.+h)
            y=base+h+r+.013*cos(a+2.6*u)-.007*sin(4*a+2.7*h)
            w=.122-.018*u+.014*sin((h+.031)*34.)+.002*sin(a*7.)
            d=.123-.014*u+.012*sin((h+.032)*37.)+.014*sin(3*a+u*1.07)*cos(a)
            if h>.045:w-=.016;d-=.016
            if h<-.023:w-=.009;d-=.009
            return V((w*cos(a),y,d*sin(a)+.008))
        for u in range(2):
            last=[]
            n=52
            hs=[-.035,-.026,-.011,.005,.017,.024,.036,.042,.049,.054]
            for j,h in enumerate(hs):
                ring=[roll(i/n,h,u) for i in range(n)]
                if j:
                    band='rib/b4804c' if k==2 and j in [2,6] else weave
                    for i in range(n):
                        v=(i+1)%n
                        p.face([last[i],ring[i],ring[v],last[v]],band,uv=[(i/n*1.417,hs[j-1]*2.1),(i/n*1.417,h*2.1),((i+1)/n*1.417,h*2.1),((i+1)/n*1.417,hs[j-1]*2.1)],smooth=True,fac=lambda q:.931+.065*sin(q.x*51.-q.y*127.))
                last=ring
            inner=[V((q.x*.503,q.y-.019,q.z*.553)) for q in ring]
            p.bridge([ring,inner],weave,.84,True)
        if k==3:
            def scarf(u,t):
                x=-.024+u*.099+.04*sin(t*3)
                y=.539-.382*t+.009*sin(u*4)
                q=front(x,y,.037)
                q.z+=.008*sin(u*11+4*t)
                return q
            patch(p,scarf,weave,11,15)
            for i in range(22):
                q=scarf(i/21,1)
                p.line([q,q+V((.007,-.06+.011*cos(2*i),.011))],.0023,weave,5)
    if k==2:
        # Webbing passes over the shoulder and runs to two buckles on the bag.
        def belt(u,t):
            x=-.153+t*.323+(u-.5)*.047
            y=.505-.447*t+(u-.5)*.029
            q=front(x,y,.018)
            q.z=max(q.z,.064+.141*sin(pi*.7*t))-.003
            return q
        patch(p,belt,'cloth/322c24',4,28)
        for s in [.083,.917]:
            contour(p,lambda t:belt(s,t)+V((0,0,.0007)),'cloth/69553f',.0011,24)
        def shoulder(u,t):
            q=belt(u,0.)
            q.x+=.006*t
            q.y+=.038*sin(pi*t)-.066*t*t
            q.z=q.z*(1.-t)+(-.131)*t
            return q
        patch(p,shoulder,'cloth/322c24',5,17,(0,1,-.14))
        for s in [.083,.917]:
            contour(p,lambda t:shoulder(s,t)+V((0,.0013,.0)),'cloth/69553f',.0011,16)
        p.box((.13,.027,.169),(.23,.175,.094),'leather/3c352e',.029,rot(y=23,z=-7))
        p.box((.154,.061,.212),(.229,.088,.019),'leather/483b34',.008,rot(y=23,z=-7))
        p.box((.149,.035,.231),(.037,.045,.009),zipper,.004,rot(y=23,z=-7))
        p.box((.151,.035,.235),(.026,.029,.009),soot,.003,rot(y=23,z=-7))
        p.box((.149,.035,.241),(.009,.051,.003),flap,.001,rot(y=23,z=-7))
        for i in range(4):p.tube(belt(.5,.223+i*.013),belt(.5,.223+i*.013)+V((0,0,.003)),.004,zipper,7)

def bellows(p,rows,m,ink=None,level=1.,sleeve=False,n=20,detail=2):
    # Small irregular radial folds break the tube silhouette at elbows and knees.
    rings=[];last=None
    for j in range((len(rows)-1)*detail+1):
        u=min(len(rows)-2,int(j/detail))
        f=j/detail-u
        y=rows[u][0]*(1-f)+rows[u+1][0]*f
        w,d=at(rows,y)
        ring=[]
        for i in range(n):
            angle=tau*i/n
            pulse=sin(y*92+2.21*sin(angle*2.7)+angle*1.6)+.411*cos(81*y-angle*6)
            roll=(.0016*sin(4*angle+5*y)+.0027*sin(6*angle-3*y)+.0036*pulse)*level
            x=(w+roll)*cos(angle)+.004*sin(y*13.)
            z=(d+roll)*sin(angle)+.003*cos(y*24.)
            h=y+(.0065*cos(angle*3+13.*y)+.0074*sin(angle-7*y))*level
            ring.append(V((x,h,z)))
        m1=m
        if ink and sleeve and -.16<y<-.096:m1=ink
        if last:
            p.bridge([last,ring],m1,smooth=True,fac=lambda v:.849+.146*cos(v.y*79.+v.x*19.))
        last=ring
        rings.append(ring)
    p.face(rings[0],m,(0,-1,0))
    p.face(rings[-1],m,(0,1,0))
    for q in [1,n//2+1]:p.line([row[q] for row in rings],.0017,m,5)
    return rings
def sleeve(p,k,coat,edge):
    c='cloth/ae7248' if k==2 else edge
    rings=bellows(p,[(-.337,.051,.056),(-.317,.067,.067),(-.29,.072,.077),(-.262,.076,.081),(-.238,.066,.071),(-.223,.071,.074),(-.203,.067,.066),(-.18,.076,.082),(-.16,.077,.083),(-.131,.079,.089),(-.11,.081,.088),(-.09,.082,.091),(-.067,.084,.093),(-.017,.086,.091),(.013,.083,.086),(.045,.069,.069),(.066,.044,.051),(.071,.018,.02)],coat,'cloth/8d4534' if k==2 else '',.77,True)
    if k==2:
        for i in (15,21):
            p.line(rings[i]+[rings[i][0]],.0033,'cloth/b5a277',6)
def forearm(p,k,coat,edge,skin):
    rings=bellows(p,[(-.274,.053,.056),(-.254,.064,.067),(-.229,.067,.066),(-.201,.064,.061),(-.176,.068,.071),(-.145,.073,.078),(-.115,.067,.069),(-.091,.074,.079),(-.061,.071,.067),(-.049,.077,.078),(-.026,.072,.073),(.003,.071,.073),(.029,.059,.067),(.042,.047,.046)],coat,level=.866)
    for i in [3,4]:p.line(rings[i]+[rings[i][0]],.0021,edge,5)
    p.lathe((0,0,0),[(-.285,.047,.046),(-.274,.057,.058),(-.253,.061,.061),(-.244,.053,.054)],'wool/352e28' if k!=1 else 'cloth/d5b49d',16)
    mitt=skin if k==1 else ('leather/382c24' if k!=3 else 'wool/936b65')
    p.lathe((0,0,0),[(-.376,.019,.027,0,.033),(-.356,.03,.044,0,.024),(-.328,.032,.048,0,.014),(-.302,.027,.039),(-.27,.028,.034),(-.254,.026,.032)],mitt,13)
    for i in range(4):
        dz=(i-1.5)*.021+.019
        y=-.409+.005*abs(i-1)
        p.lathe((0,0,dz),[(y,.004,.004,.033,.004),(y+.006,.009,.009,.032,.004),(y+.02,.011,.011,.021,.005),(y+.038,.0118,.0116,.011,.004),(-.357,.012,.012),(-.341,.011,.011)],mitt,9)
    p.orb((.023,-.327,.049),(.018,.049,.021),mitt,11,7,rot(x=-32,z=18))
    if k!=1:
        for j in range(3):contour(p,lambda t:(-.032+.005*t,-.305-.049*t,-.011+.018*j+.025*t),sew,.0012,5,4)
def trousers(p,k,col):
    bellows(p,[(-.438,.067,.074),(-.41,.077,.081),(-.367,.079,.086),(-.341,.072,.081),(-.312,.078,.079),(-.279,.083,.089),(-.163,.086,.104),(-.1,.092,.111),(-.028,.096,.117),(.045,.102,.107),(.083,.098,.091)],col,level=.834,n=18)
def shin(p,k,col,shoe):
    bellows(p,[(-.359,.07,.078),(-.331,.066,.081),(-.296,.078,.085),(-.269,.075,.075),(-.242,.067,.069),(-.209,.067,.073),(-.178,.073,.082),(-.134,.077,.081),(-.087,.076,.083),(-.048,.08,.086),(-.014,.078,.08),(.022,.074,.071),(.042,.066,.07)],col,level=1.,n=18)
    p.lathe((0,-.47,0),[(.027,.068,.139,0,.051),(.043,.071,.146,0,.057),(.073,.073,.147,0,.058),(.093,.071,.139,0,.055),(.112,.07,.116,0,.041),(.148,.062,.085,0,.019),(.196,.065,.081),(.21,.066,.082),(.214,.061,.074)],shoe,20)
    p.lathe((0,-.47,0),[(.003,.071,.151,0,.057),(.015,.074,.154,0,.057),(.031,.076,.155,0,.057),(.038,.076,.153,0,.057),(.04,.073,.152,0,.057)],'leather/211f1e',19)
    for i in range(8):
        z=-.064+i*.034
        p.box((0,-.464,z),(.114,.012,.016),soot,.003)
    for j in range(4):
        h=.129+j*.017
        z=.126-.007*j
        p.line([(-.046,h-.47,z-.027),(0,h-.471,z),(.046,h-.47,z-.027)],.004,'cloth/2e211e',6)
        for side in [-1,1]:
            p.tube((.043*side,h-.47,z-.042),(.043*side,h-.47,z-.027),.008,zipper,8)

