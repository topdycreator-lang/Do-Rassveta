"""Cast radiators, the window detail and the small stainless sink."""
from forge import *
brass='metal/bca674';silver='metal/d3cfc6';dark='metal/48433b';enamel='enamel/f3ecde'
def radiator(p,x,y,z,n=13,w=.092,side=1):
    B=p.box;T=p.tube
    ox=(n-1)*.5*w
    for i in range(n):
        xx=x+i*w-ox
        # The centre plates are narrow and the waterways thicken at the bosses.
        for s in [-1,1]:
            p.lathe((xx,y,z+s*.042),[(-.258,.031,.033),(-.249,.039,.037),(-.204,.041,.039),(-.17,.029,.031),(-.131,.024,.029),(.126,.024,.03),(.172,.028,.031),(.203,.041,.04),(.24,.041,.038),(.255,.034,.033)],enamel,10)
            B((xx,y,z+s*.068),(.04,.391,.015),'enamel/e0d9c6',.007)
        B((xx,y,z),(.02,.436,.116),enamel,.009)
        for k in [-1,1]:
            B((xx,y+.214*k,z),(.078,.081,.133),enamel,.025)
    for k in [-1,1]:
        a=y+k*.212
        T((x-ox-.048,a,z),(x+ox+.048,a,z),.039,enamel,12)
        for u in [-1,1]:
            T((x+u*(ox+.043),a,z),(x+u*(ox+.075),a,z),.049,'enamel/e9dcc8',6)
        # Both capped end and pipe unions are accounted for.
        end=x+side*(ox+.252)
        T((x+side*(ox+.064),a,z),(end,a,z),.024,'enamel/e8dece',10)
        T((x+side*(ox+.094),a,z),(x+side*(ox+.129),a,z),.034,'metal/b5a080',6)
        T((end,a,z),(end,a+k*.116,z),.028,'enamel/e8dece',9)
        p.orb((end,a,z),(.027,.027,.027),'enamel/e8dece',9,4)
        T((end,a+k*.086,z),(end,a+k*.093,z),.037,dark,8)
        for u in [-1,1]:
            B((x+u*(ox-.094),a-.027,z+.073),(.041,.032,.18),'metal/858071',.008)
            B((x+u*(ox-.094),a-.073,z+.116),(.052,.109,.029),'metal/ab9878',.006)
    for k in [-1,1]:
        end=x+side*(ox+.252)
        a=y+k*.322
        stop=.847 if k==1 else .018
        T((end,a,z),(end,stop,z),.026,enamel,11)
        T((end,stop,z),(end,stop,z+.163),.026,enamel,10)
        p.orb((end,stop,z),(.026,.026,.026),enamel,9,4)
        T((end,stop,z+.089),(end,stop,z+.14),.049,'metal/d0c6b8',10)
def sink(p):
    B=p.box;T=p.tube
    cream='enamel/fdf3e3';rim='metal/bec0b6';steel='metal/999990';body='metal/808787'
    def plank(x1,x2,z1,z2):
        B(((x1+x2)/2,.901,(z1+z2)/2),(x2-x1,.054,z2-z1),cream,.009)
    plank(.365,1.022,-2.773,-1.167)
    plank(.365,1.022,-.696,-.498)
    plank(.365,.449,-1.173,-.689)
    plank(.911,1.022,-1.173,-.689)
    # Deep stainless bowl, inside faces, cap rim, and drainage holes.
    pts=[]
    for h,rx,rz,r in [(.931,.262,.256,.038),(.943,.244,.248,.041),(.943,.216,.224,.042),(.932,.198,.211,.041),(.873,.182,.193,.038),(.869,.167,.172,.037)]:
        row=[]
        for i in range(24):
            k=i//6
            a=(k+(i%6)/5)*pi*.5
            cx=1 if k in [0,3] else -1
            cz=1 if k<2 else -1
            row.append(V((.68+(rx-r)*cx+r*cos(a),h,-.929+(rz-r)*cz+r*sin(a))))
        pts.append(row)
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        for j in range(24):
            h=(j+1)%24
            p.face([a[j],b[j],b[h],a[h]],rim if i<=2 else steel,(0,1,0),smooth=True,fac=1. if i<3 else .807)
    p.face(pts[-1],body,(0,1,0))
    T((.717,.869,-.933),(.717,.873,-.933),.047,rim,19)
    T((.717,.872,-.933),(.717,.874,-.933),.037,dark,19)
    for j in range(4):
        T((.717-.027+.018*j,.875,-.905),(.717-.027+.018*j,.875,-.961),.003,steel,6)
    T((.963,.926,-.951),(.963,.96,-.951),.042,silver,13)
    T((.961,.946,-.951),(.961,1.122,-.951),.022,silver,13)
    for s in [-1,1]:
        zz=-.951+s*.098
        T((.961,.984,-.951),(.961,.984,zz),.025,rim,11)
        T((.961,.984,zz),(.961,1.034,zz),.018,silver,12)
        for d in [0,pi/2]:
            T((.961+.034*cos(d),1.032,zz+.034*sin(d)),(.961-.034*cos(d),1.032,zz-.034*sin(d)),.011,cream,8)
        T((.961,1.034,zz),(.961,1.044,zz),.013,'metal/b73f36' if s==1 else 'metal/334e7f',9)
    line=[(.961,1.109,-.951),(.961,1.174,-.951),(.957,1.191,-.951),(.941,1.201,-.951),(.921,1.203,-.951),(.716,1.203,-.951),(.696,1.196,-.951),(.683,1.183,-.951),(.683,1.147,-.951)]
    p.line(line,.016,silver,10)
    T((.683,1.168,-.951),(.683,1.128,-.951),.019,steel,11)
    T((.683,1.13,-.951),(.683,1.126,-.951),.014,dark,10)
    # A sponge and a small stained soap dish.
    B((.735,.942,-.598),(.186,.028,.116),'metal/f5ebd7',.013,rot(y=-8))
    B((.731,.962,-.597),(.139,.031,.087),'wool/aba84a',.014,rot(y=6))
    B((.731,.978,-.597),(.139,.009,.087),'wool/26483b',.004,rot(y=6))
def cushion(p,c,d,m,rotation,a):
    # Gathered seams pull into the stuffing at the perimeter.
    v=V(c);w,h,u=d
    def shape(x,k=.39):return math.copysign(abs(x)**k,x)
    rings=[]
    for j in range(21):
        t=(j/20-.5)*pi
        row=[]
        for i in range(32):
            f=i*tau/32
            s=shape(cos(f))*shape(cos(t));b=shape(sin(f))*shape(cos(t))
            y=shape(sin(t))
            z=b*(1-.119*sin(4*y+s)*sin(3.43*s)**2)*(.971+.024*cos(26*s+4*y)*abs(y)**3)
            x=s*(.984+.028*sin(21*y+a)*abs(s))
            row.append(v+rotation@V((x*w*.5,y*h*.5,z*u*.5)))
        rings.append(row)
    p.bridge(rings,m,smooth=True)
    mid=rings[10]
    p.line(mid+[mid[0]],.0033,'cloth/8c5847',5)

