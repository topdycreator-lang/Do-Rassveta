"""Neutral telephone leads, metal token. Bend in the game with flex.gdshader."""
from forge import *
def items():
    for kind in ['TwistedCord','MetalCord']:
        p=Mesh(kind)
        twist=kind=='TwistedCord'
        steps=228 if twist else 64
        turns=19 if twist else 0
        arm=.0104 if twist else 0
        section=.00328 if twist else .0089
        ring=9
        rows=[]
        for i in range(steps+1):
            t=i/steps
            phi=tau*turns*t
            center=V((arm*cos(phi),.42*t,arm*sin(phi)))
            x=V((cos(phi),0,sin(phi)))
            y=V((-arm*tau*turns*sin(phi),.42,arm*tau*turns*cos(phi))).normalized()
            z=x.cross(y).normalized()
            rows.append([center+section*(cos(a*tau/ring)*x+sin(a*tau/ring)*z) for a in range(ring)])
            if i:
                for a in range(ring):
                    b=(a+1)%ring
                    p.face([rows[-2][a],rows[-1][a],rows[-1][b],rows[-2][b]],"metal/242225",uv=[((i-1)/steps,a/ring),(i/steps,a/ring),(i/steps,(a+1)/ring),((i-1)/steps,(a+1)/ring)],smooth=True)
        p.finish()
    # Brass city telephone token with a central through-hole, roll edge and embossed receiver.
    p=Mesh("Token")
    coin="metal/c59b58"
    rows=[(-.00175,.004),(-.00175,.0157),(-.0021,.016),(-.0021,.0177),(-.0018,.018),(.0018,.018),(.0021,.0177),(.0021,.016),(.00175,.0157),(.00175,.004),(-.00175,.004)]
    p.lathe((0,0,0),rows,coin,32,rot(x=90),caps=False)
    for face in [-1,1]:
        p.line([(-.009,.004,face*.0019),(-.007,.008,face*.0019),(-.003,.009,face*.0019),(.003,.009,face*.0019),(.007,.008,face*.0019),(.009,.004,face*.0019)],.00093,'metal/f0d781',6)
        for k in [-1,1]:p.tube((k*.007,.005,face*.0019),(k*.011,.004,face*.0019),.0014,coin,8)
        for k in range(12):
            a=k*tau/12
            p.orb((cos(a)*.014,sin(a)*.014,face*.00182),(.00073,.00073,.00069),coin,8,4)
    p.finish()

