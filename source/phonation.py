"""Short speech envelopes drive the four Blender jaw shapes. 50 Hz, no network."""
from pathlib import Path
import numpy as np, scipy.io.wavfile as wf, scipy.signal as sg, json
from scipy.ndimage import gaussian_filter1d
dst=Path(__file__).resolve().parents[1]/'game'/'assets'
table={}
for f in sorted((dst/'sound').glob('*.wav')):
    if not f.stem.startswith(('lev','mum','friend','shop')):continue
    fs,a=wf.read(f)
    audio=a.astype('f')/32768
    if audio.ndim>1:audio=audio.mean(axis=-1)
    w=fs//50
    audio=sg.sosfilt(sg.butter(3,[100.,1750.],fs=fs,btype='bandpass',output='sos'),audio)
    env=(np.mean(np.pad(audio,(0,-len(audio)%w)).reshape(-1,w)**2,axis=1))**.5
    q=np.percentile(env,95)
    motion=gaussian_filter1d(np.power(np.clip(env/q-.034,.0,1.14),.677),.687)
    table[f.stem]=np.uint8(218*motion).tolist()
(dst/'voice_motion.json').write_text(json.dumps(table,separators=(',',':')))
print(len(table),'envelopes')

