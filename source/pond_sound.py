"""Short Foley effects for the hockey box. No music, all impulses generated locally."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
folder=Path(__file__).resolve().parents[1]/'game/assets/sound'
rate=24000
r=np.random.default_rng(108)
def second(t):return np.arange(int(rate*t))/rate
def knock(t,hz,decay,x):
    time=np.maximum(t-x,0)
    return (t>x)*np.sin(2*np.pi*hz*time)*np.exp(-time/decay)
def contact(t,start,base,weight,tone=.6):
    time=np.maximum(0,t-start)
    hit=signal.sosfilt(signal.butter(2,[550,6700],'bandpass',fs=rate,output='sos'),r.normal(0,1,len(t)))
    return weight*(tone*hit*(t>start)*np.exp(-time/.007)+sum(knock(t,x*base,.052/x,start)/x**.71 for x in (1.,1.61,2.553,4.87,7.77)))
def finish(key,x):
    for delay,vol in [(.031,.107),(.054,.092),(.097,.05),(.131,.029)]:
        k=int(rate*delay)
        x[k:]+=x[:-k]*vol
    x=x/max(abs(x))
    x=np.tanh(x*1.35)
    x[-540:]*=np.linspace(1,0,540)
    write(folder/(key+'.wav'),rate,(x*26300).astype('<i2'))
t=second(.53)
finish('puck',contact(t,.006,292,1.3)+contact(t,.018,561,.69,.38)+contact(t,.008,131,.33,.62))
finish('post',contact(t,.006,641,.42)+sum(knock(t,f,.117,.014)*a for f,a in [(827,.91),(1173,.36),(1743,.33),(3355,.11)]))
finish('rim',contact(t,.007,126,.742)+contact(t,.035,291,.47)+contact(t,.063,167,.217))
t=second(.961)
p=np.zeros_like(t)
for i,(delay,volume) in enumerate([(.0,1.),(.123,.373),(.263,.599),(.345,.317),(.409,.199),(.485,.098)]):
    p+=contact(t,delay,473,volume,.72)
    for f in (908,1746,2249,2866,3942,5058):p+=volume*r.uniform(.09,.49)*knock(t,f*r.uniform(.99,1.01),.116,delay+.003)
finish("tin",p)
t=second(1.22)
grain=signal.sosfilt(signal.butter(2,[850,6320],'bandpass',fs=rate,output='sos'),r.normal(0,1,len(t)))
tremor=signal.sosfilt(signal.butter(3,72,fs=rate,output='sos'),r.normal(0,1,len(t)))
finish("skid",grain*(.072+.388*abs(tremor))*(.04+np.sin(.02+t*np.pi/1.26))**.45*(1.24-.63*t))

