"""43 second stereo edit of the cast and location sound. 
Run with score.wav and an output path, using the same game assets as the build.
"""
import sys,math
from pathlib import Path
from scipy.io import wavfile
import numpy as np
from scipy import signal,ndimage
ASSETS=Path(__file__).resolve().parents[2]/"game/assets/sound"
rate=48000
length=43.
n=int(rate*length)
bed=np.zeros((n,2),'f')
foley=np.zeros_like(bed)
dialogue=np.zeros_like(bed)
def read(name,src=None):
    f,orig=wavfile.read(src if src else ASSETS/(name+".wav"))
    data=orig.astype('f')/(32768. if orig.dtype==np.int16 else 1.)
    if f!=rate:
        div=math.gcd(rate,f)
        data=signal.resample_poly(data,rate//div,f//div,axis=0)
    if data.ndim==1:data=np.column_stack([data,data])
    return np.asarray(data[:,:2],dtype='f')
def db(x):return 10.**(x*.05)
def add(name,start,gain,pan=0.,duration=None,offset=0.,fin=.018,fout=.055,rel=None,dst=foley,source=None,voice=False):
    data=read(name,source)
    if duration is not None:data=data[int(offset*rate):int((offset+duration)*rate)]
    elif offset:data=data[int(offset*rate):]
    i=int(round(start*rate))
    data=data[:n-i].copy()
    w=np.arange(len(data))/float(rate)
    shape=np.clip(np.minimum(w/fin,(w[-1]-w)/fout),0.,1.)
    if rel:shape*=np.interp(w,[s for s,g in rel],[db(g) for s,g in rel])
    if voice:
        # Keep consonants, reduce abrupt peak differences between characters.
        high=signal.butter(2,89,'high',output='sos',fs=rate)
        data=signal.sosfilt(high,data,axis=0)
        pulse=np.sqrt(np.maximum(0.,ndimage.uniform_filter1d(np.mean(data*data,axis=1),int(.052*rate))))
        shape*=np.clip((.09/(.0001+pulse))**.45,.46,1.55)
    data*=shape[:,None]*db(gain)*np.array([math.sqrt(1.-pan),math.sqrt(1.+pan)])
    dst[i:i+len(data)]+=data
    if voice:
        for ms,l,r in [(.031,-27,-29),(.046,-31,-27),(.089,-32,-34),(.124,-38,-34)]:
            k=i+int(ms*rate)
            dst[k:k+len(data)]+=data*np.array([db(l),db(r)])
def voice(key,t,gain,pan=.0):
    add(key,t,gain,pan,fin=.009,fout=.066,dst=dialogue,voice=True)
add("",0,9.,fin=.037,fout=1.03,dst=bed,source=sys.argv[1])
# Receding bus, snow, and an echo from the far lanes.
add('road',0,-14,.18,8.35,fin=.119,fout=2.7)
add('wind',0,-18,-.16,fin=.14,fout=2.8,rel=[(0,-1),(4,1),(6.1,-3),(12,-4),(15,-2),(16,-14),(19,-14),(20,-1),(24,-1),(27,-3),(29.5,2),(30,-9),(33,-14)])
add('bus',.0,-7.3,-.12,5.6,1.83,.046,.33,[(0,1.2),(1.2,0),(2.6,-4.7),(3.9,-12),(5.3,-29)])
add('snow2',4.01,-5.7,-.076)
add('snow4',4.58,-6.7,.095)
add('snow1',5.09,-11.7,-.075)
add('breath',5.12,-17.,.12)
voice('friend0',6.08333,-.74,-.023)
add('paper',10.798,-4.77,-.064)
add('coin',11.842,-9.919,.164)
add('latch',12.364,-15.,-.124,.59,.041,fout=.126)
add('ring',12.481,-13.,-.19,.76,.03,fout=.148)
voice('mum0',12.94,-2.74,.043)
add('roomtone',15.48,-18.,.076,4.782,fin=.46,fout=.913)
add('hinge',15.89,-19.,-.27,.915,.386,fout=.337)
add('paper',17.842,-5.44,.09)
add('coin',18.469,-13.94,.118)
add('snow2',19.103,-6.,-.27)
add('bark1',19.073,-10.6,-.23,.739,fout=.139)
voice('lev0',19.41667,-.86,-.038)
add('ice4',24.085,-7.7,-.047)
add('ice2',24.602,-8.2,.176)
add('lock',25.032,-8.36,-.18,.922,fout=.156)
add('glass',26.294,-11.95,.116,.967,fout=.239)
add('switch',27.939,-1.7)
add('buzz',28.14,-15.58,-.13,1.91,fin=.052,fout=.46)
add('stone1',29.787,-6.,-.18)
add('button',30.124,-5.7,.134)
add('eopen',30.435,-10.,-.04,2.,.064,fout=.273)
add('key',32.31,-8.,-.18)
add('paper',32.43,-8.,-.09)
voice('mum5',32.623,-2.449,-.042)
add('roomtone',32.142,-20.,.22,fin=.196,fout=.65)
add('boil',33.985,-15.,-.147,2.073,6.,.176,.199)
add('pour',35.781,-6.427,-.16,2.874,.694,fin=.256,fout=.749)
add('glass',38.083,-17.56,-.06,.42,fout=.196)
add('road',38.3,-21.,-.18,fin=.95,fout=.961)
add('wind',38.03,-21.,.17,4.83,6.41,.63,1.017)
side=ndimage.maximum_filter1d(np.max(abs(dialogue),axis=1),int(rate*.20))
env=ndimage.uniform_filter1d(np.clip(side*2.39,0.,1.),int(rate*.36))
mix=(1.-env*.372)[:,None]*bed+(1.-env*.246)[:,None]*foley+dialogue
print('Mix peak and average before mastering',abs(mix).max(),10.*np.log10(np.mean(mix**2)))
# Stereo-linked look-ahead limiter. Slow release prevents flutter on the engine tail.
x=mix*db(4.05)
peak=ndimage.maximum_filter1d(np.max(abs(x),axis=1),int(rate*.057))
atten=ndimage.uniform_filter1d(np.minimum(1.,.817/(peak+.0001)),int(rate*.017))
master=x*atten[:,None]
print('Output mix',len(master)/rate,'s. Peak',20.*np.log10(np.max(abs(master))),'dBFS, RMS',10.*np.log10(np.mean(master**2)))
wavfile.write(sys.argv[2],rate,np.clip(master*32767,-32768,32767).astype('<i2'))

