"""Directional fibres, cotton rib and fine skin pores for the street cast."""
import materials as M
from materials import *
M.rng=np.random.default_rng(8158)
rng=M.rng
macro=fb(5,450,.653)
mottles=fb(38,512,.686)
g=noise(1024)
i=noise(1024)
u=noise(128)
pore=sat((nd.gaussian_filter(g,.5,mode='wrap')-.71)*1.09)
tone=c([242,233,227])+grey(g*1.29+mottles*1.54+macro*2.71+u*1.42-14.74*pore)
tone[:,:,1:]-=grey(macro)*2.1
save("skin",tone,.49+g*.003+u*.0028-.026*pore,.667+.035*macro+.08*pore,.594)
# Natural curved tufts running mostly along the V direction. A fraction are pale guard hairs.
shear=noise(18,9)*.002+noise(4,4)*.0042
def fibres(f,r,offset=0):
    a=noise(f,r)
    return nd.map_coordinates(a,[Y*N,(X+shear+offset)*N],mode='grid-wrap',order=1)
clumps=fibres(121,19)
long=fibres(578,21)
q=fibres(922,68,.004)+.37*i
white=sat((long-1.11)*.795+.133*q)
black=sat((-long-.81)*.846-.168*q)
hair=q*8.74+clumps*7.66+macro*6.6+long*10.8+9.*white-24.1*black+g*1.42
save("fur",c([221,215,204])+grey(hair),.501+clumps*.053+long*.103+.054*q+.012*i,.736+.067*g-.104*white,1.368)
# Two-colour scarf. Scaled texels follow the weft at the bend.
warp=X*128.+.016*u+.166*np.cos(2.*math.pi*Y*47.)
knit=np.abs(np.sin(2*math.pi*(warp+.21*np.sin(2*math.pi*warp))*0.5))
loop=.5+.5*np.cos(math.pi*2*(Y*148.+.23*knit+.06*macro))
strand=.71*knit+.22*loop+.087*g
save("rib",c([213,209,204])+grey(strand*27.+mottles*3.97+macro*5.61+g*5.25),.331+.269*strand+.036*u,.81+.02*g,1.16)

