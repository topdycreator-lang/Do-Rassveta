"""Lightly weathered painted timber, ripple knit, linoleum, and trampled matting."""
from age import source,lum,bias,fields
from materials import *
import materials as M
import scipy.ndimage as nd
M.rng=np.random.default_rng(1281)
random.seed(1232)
macro,fine,run,grain=fields()
d=source('wood_peeling_paint_weathered')
loss=sat((d[:,:,0]-d[:,:,2]-24)*.052)
stain=sat((macro*.63+run*.49+fine*.17+.31))
m=sat(loss**2*stain**3-.036)
chips=crackmap(3)
a=blend(c([223,215,196])+grey(macro*3.+run*5.2+grain*3.1+fine*4.4),d*.68+39,m*.936)-grey(chips*27.)
save('enamel',a,.48-.098*m+run*.025+fine*.007+grain*.009-.079*chips,.414+.221*m+fine*.039+grain*.027,1.635)
# Clean nickel and worn chrome are distinct from the oxidised steel outside.
scuff=crackmap(5)
grainy=fb(29,527,.87,.19)
buff=sat(macro*.21+.032*grain+.226*grainy)
v=grain*2.7+run*2.1+fine*5.2+macro*2.06+grainy*4.-31.*scuff
a=c([222,222,219])+grey(v)
save('metal',a,.471+grain*.011+fine*.006-.049*scuff+.004*run,.368+.067*grainy+.106*scuff-.137*buff,.72)
# Herringbone doormat in two natural hues.
ax=X*24
ay=Y*11
stitch=np.sin(2*math.pi*(ax+np.abs((ay%1.)-.5)))
loops=(.63+.23*stitch+.041*grain+.117*fine)
band=np.maximum(abs(Y-.5),abs(X-.5))
ring=sat(1.-np.abs(band-.406)*27.)
stripe=sat((band-.457)*65.)
a=blend(c([89,59,39])+grey(loops*24+grain*8+macro*14),c([48,37,35])+grey(loops*23+grain*6+macro*12),ring+stripe)
save("rush",a,.43+loops*.159-.052*ring+.028*grain,.853+.032*grain,1.612)

