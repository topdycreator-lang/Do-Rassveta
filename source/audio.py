"""Edit permitted Sound takes and author short non-musical one-shots. 24kHz mono."""
import numpy as np
import scipy.io.wavfile as wf, scipy.signal as sg
from functools import lru_cache
from pathlib import Path
import sys,json,os
root=Path(__file__).resolve().parents[1]
folder=root/'game/assets/sound'
raw=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'work/takes'
SR=24000
rng=np.random.default_rng(1981)
def filt(w,f,mode='lowpass',n=2):
    return sg.sosfilt(sg.butter(n,f,btype=mode,fs=SR,output='sos'),w)
def time(l):return np.arange(round(l*SR))/SR
def noise(l):return rng.normal(size=len(time(l)))
def amp(a,fade=.011,end=.053):
    b=a.copy();f=min(len(a)//3,int(fade*SR));g=min(len(a)//3,int(end*SR))
    if f:b[:f]*=np.linspace(0,1,f)
    if g:b[-g:]*=np.linspace(1,0,g)
    return b
@lru_cache(None)
def rawclip(k):
    rate,a=wf.read(str(raw/(k+'.wav')))
    if a.ndim>1:a=a.mean(1)
    return sg.resample_poly(a.astype('f')/32768,SR,rate)
def take(k,a=0,b=120):
    return rawclip(k)[round(a*SR):round(b*SR)].copy()
def norm(a,t=.84):
    return a*(t/(np.max(np.abs(a))+.000001))
def store(k,a,peak=.8):
    a=norm(a,peak)
    wf.write(str(folder/(k+'.wav')),SR,np.int16(np.clip(a,-.97,.97)*32767))
def loop(a,t=1.5):
    l=int(t*SR);w=np.linspace(0,1,l)
    a[:l]=a[:l]*np.sqrt(w)+a[-l:]*np.sqrt(1-w)
    return a[:-l]
def trim(a,start=-46):
    i=np.where(abs(a)>10**(start/20)*abs(a).max())[0]
    return a[max(0,i[0]-int(.065*SR)):min(len(a),i[-1]+int(.148*SR))]
def sounds():
    store('wind',loop(filt(take('yard'),51,'highpass')))
    store('bus',amp(take('bus'),.07,.73))
    for i,(k,starts) in enumerate([('boot',[1.65,2.79,3.93,4.91,7.27,9.38]),('ice',[1.91,2.57,3.34,4.64,7.03,8.72]),('concrete',[.26,1.46,2.62,3.79,4.94,6.09])]):
        for j,start in enumerate(starts):
            a=amp(trim(filt(take(k,start,start+(.62 if i==0 else .48)),64,'highpass')),.008,.077)
            if k=='boot':
                store('snow'+str(j),a)
                if j==0:store('paper',filt(a,889,'highpass'))
            if k=='ice':store('ice'+str(j),a)
            if k=='concrete':
                store('stone'+str(j),a)
                t=np.arange(len(a))/SR
                grit=noise(len(t)/SR)
                b=norm(filt(grit,(740,5000),'bandpass')*np.exp(-13*t)*np.sin(t*28)**2)
                store('asphalt'+str(j),norm(a)+.36*b)
                echo=np.concatenate([np.zeros(511),a*.18,np.zeros(267),a*.065])
                g=np.zeros(len(echo));g[:len(a)]=a
                store('stairs'+str(j),echo+g)
                store('wood'+str(j),norm(filt(a,670))+.26*norm(a)+np.sin(t*2*np.pi*(112+j*4))*np.exp(-17*t)*.19)
    store('latch',amp(take('door',.27,1.633)))
    store('shut',amp(take('door',6.53,8.2)))
    store('switch',amp(take('kettle',.482,.963)))
    store('pour',amp(take('tea',.56,6.64)))
    a=take('boil',1.3,12.18);x=np.linspace(0,1,len(a))
    store('boil',amp(a*(.07+.93*x**1.3),.32,.66))
    for k,s,e in [('eclose',.42,2.42),('eopen',12,15.55),('moving',3.,10.7)]:
        a=take('lift',s,e)
        store(k,loop(a,.88) if k=='moving' else amp(a))
    for j,(s,e) in enumerate([(.51,1.79),(2.9,4.32),(5.59,6.814)]):store('bark'+str(j),amp(take('dog',s,e)))
    voices=json.loads((root/'source/dialogue.json').read_text())
    for k,lines in voices.items():
        for j,(s,e,txt) in enumerate(lines):
            n=k
            if k=='lev' and j>=4:
                n='last';s-=21;e-=21
            a=trim(take(n,s-.27,e+.32),-41)
            a=filt(a,82,'highpass')
            if k=='mum':a=filt(a,(260,3460),'bandpass')
            else:a=filt(a,7460)
            a=norm(a)
            if k in ('friend','lev'):
                # Match the spectral balance between shots.
                rms=lambda a:np.sqrt(np.mean(a*a))
                parts=[filt(a,f,'bandpass') for f in [(97,315),(316,1620),(1620,7200)]]
                a=.48*a+.52*sum(p*np.clip(n*rms(a)/max(.00001,rms(p)),.48,1.87) for p,n in zip(parts,[.71,.61,.26]))
            store(k+str(j),amp(np.tanh(a*1.45),.015,.069))
def extras():
    for n,band in [('vent',(70,315)),('road',(66,962)),('hiss',(235,3772)),('roomtone',(90,542))]:
        t=time(12)
        a=norm(filt(noise(12),band,'bandpass'))
        if n=='vent':a+=np.sin(t*2*np.pi*99.8)*(.15+.02*np.sin(t*1.8))
        if n=='road':a*=.56+.22*np.sin(t*1.6)+.16*np.sin(t*2.61)
        store(n,loop(a))
    for n,f in [('key',771),('coin',3128),('buzz',81),('snap',322),('ring',463),('button',1169),('click',241),('glass',2610),('lock',623)]:
        l={'buzz':.54,'ring':1.7,'coin':.49,'glass':.711}.get(n,.217)
        t=time(l);d=11./l
        a=noise(l)*np.exp(-96*t)*.52
        if n=='buzz':a+=sg.sawtooth(2*np.pi*f*t,.93)*.64
        if n=='ring':a+=np.sin(2*np.pi*f*t)*.4*sg.square(t*12.44,.27).clip(0,1)
        for i,c in enumerate([1,1.637,1.975,2.148,2.67]):
            a+=np.sin(2*np.pi*f*c*t)*np.exp(-t*d*(.42+i*.2))/(i+1)
        store(n,amp(a,.002,.047))
    t=time(1.4);f=197+93*np.sin(t*3.7)+9*np.sin(t*71.)
    phase=np.cumsum(f)*2*np.pi/SR
    store('hinge',amp((np.sin(phase)+.26*np.sin(2.021*phase)+noise(1.4)*.057)*(.8+.2*np.sin(t*23)),.25,.45))
    t=time(.94)
    store('breath',amp(filt(noise(.94),(330,1430),'bandpass')*np.abs(np.sin(np.pi*t/.94))**2.1,.067,.18))
if __name__=='__main__':
    if raw.exists():sounds()
    extras()
