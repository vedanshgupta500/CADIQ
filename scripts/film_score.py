"""Original 120 BPM electronic-funk score, composed for the 60-second edit."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write

OUT=Path(__file__).resolve().parents[1]/'recordings/launch-film'
SR=44100;D=60;audio=np.zeros((SR*D,2),np.float32);rng=np.random.default_rng(32)
def add(v,t,g=.5,pan=0):
 i=int(t*SR);n=min(len(v),len(audio)-i)
 if n<=0 or i<0:return
 audio[i:i+n,0]+=v[:n]*g*np.sqrt((1-pan)/2);audio[i:i+n,1]+=v[:n]*g*np.sqrt((1+pan)/2)
def noise(d,hz=4000):
 n=rng.normal(0,1,int(SR*d));return sosfilt(butter(2,hz,'highpass',fs=SR,output='sos'),n)
def kick(t,g=1):
 x=np.arange(int(.43*SR))/SR;phase=2*np.pi*(47*x+105*.025*(1-np.exp(-x/.025)))
 v=np.sin(phase)*np.exp(-x*10)+.12*noise(.43,6000)*np.exp(-x*180);add(np.tanh(v*1.5),t,g*.68)
def snare(t,g=1):
 x=np.arange(int(.24*SR))/SR;v=noise(.24,1200)*np.exp(-x*23)*.65+np.sin(2*np.pi*185*x)*np.exp(-x*32)*.24
 for d in [0,.009,.018]:add(v,t+d,g*.30,(-.07 if d else .07))
def hat(t,g=.1,opened=False,pan=.3):
 dur=.23 if opened else .065;x=np.arange(int(SR*dur))/SR;v=noise(dur,7800)*np.exp(-x*(20 if opened else 85));add(v,t,g,pan)
def tone(midi,t,d,g,kind='pluck',pan=0):
 x=np.arange(int(SR*d))/SR;f=440*2**((midi-69)/12)
 if kind=='bass':
  v=sum(np.sin(2*np.pi*f*k*x)/k for k in range(1,7));v=sosfilt(butter(2,650,fs=SR,output='sos'),v);env=np.minimum(x/.006,1)*np.minimum((d-x)/.04,1)*np.exp(-x*2)
 elif kind=='chord':
  v=(np.sin(2*np.pi*f*x+.8*np.sin(2*np.pi*f*2*x)*np.exp(-x*9)))+.13*np.sin(2*np.pi*f*1.003*x)
  env=np.minimum(x/.008,1)*np.exp(-x*8)*np.minimum((d-x)/.04,1)
 else:
  v=np.sin(2*np.pi*f*x+1.4*np.sin(2*np.pi*f*2*x)*np.exp(-x*12))+.19*np.sin(2*np.pi*f*2*x)
  env=np.minimum(x/.004,1)*np.exp(-x*4.5)*np.minimum((d-x)/.04,1)
 v=v*env
 if kind!='bass':
  # Pump the upper parts around the four-on-the-floor kick.
  beatphase=((x+t)%.5);v*=.52+.48*np.minimum(beatphase/.14,1)
 add(v,t,g,pan)
 if kind=='pluck':
  add(v,t+.375,g*.24,-pan);add(v,t+.75,g*.10,pan)

# Dm9 / Bbmaj7 / Fmaj9 / C6. Roots have their own low register.
chords=[([53,57,60,64],38),([53,57,62,65],34),([52,57,60,67],29),([52,57,60,62],36)]
for bar in range(30):
 t=bar*2;ch,root=chords[bar%4]
 if bar==29:ch,root=chords[0]
 breakdown=42<=t<46
 for b in range(4):
  at=t+b*.5
  if at>=58:continue
  if not breakdown:kick(at,.86 if at<4 else 1)
  if b in [1,3] and at>=4 and not breakdown:snare(at)
  if at>=2:
   for q in range(2):hat(at+q*.25,.075 if q==0 else .115,opened=(b==3 and q==1),pan=(-.35 if q else .35))
 if t>=4 and t<58 and not breakdown:
  for beat,pitch,d in [(0,root,.27),(.75,root,.19),(1.5,root+12,.18),(2,root,.25),(2.75,root+7,.18),(3.5,root+12,.17)]:tone(pitch,t+beat*.5,d,.27,'bass')
 if t>=8:
  for beat in [.5,1.75,2.5,3.5]:
   for i,p in enumerate(ch):tone(p,t+beat*.5,.55,.105,'chord',(i-1.5)*.24)
 if t>=16 and bar%4 in [0,1,2] and not breakdown and t<56:
  # Repeated syncopated motif, one altered ending and a phrase rest.
  motif=[(0.5,ch[1]+12,.16),(1.25,ch[2]+12,.20),(2.0,ch[3]+12,.45),(3.25,ch[2]+12,.26)]
  if bar%4==2:motif=[(.5,ch[2]+12,.16),(1.25,ch[1]+12,.2),(2,ch[0]+12,.65)]
  for beat,p,d in motif:tone(p,t+beat*.5,d,.13,'pluck',.18)
 if bar%4==3 and t>=8 and t<56:
  for k in range(4):snare(t+1.5+k*.125,.18+k*.09)
# A rising filtered sweep anticipates the cover change and exploded reveal.
for start,end in [(22,25),(43,46)]:
 d=end-start;x=np.arange(int(SR*d))/SR;v=noise(d,1800)*(x/d)**2*.10;add(v,start,.7)
for at in [25,30,34,38,46,54]:
 x=np.arange(int(.9*SR))/SR;v=noise(.9,3500)*np.exp(-x*5);add(v,at,.16,-.15)
 # Bright tactile approval accent.
 tone(86,at,.25,.07,'pluck',-.3);tone(93,at+.05,.3,.05,'pluck',.3)
kick(58,.8)
for p in [50,57,60,64,69]:tone(p,58,1.95,.12,'chord',0)
timeline=np.arange(len(audio))/SR
audio*=np.minimum(1,timeline/.03)[:,None]*np.minimum(1,(60-timeline)/.65)[:,None]
audio=np.tanh(audio*1.35);audio/=max(1,np.max(np.abs(audio))/.95)
write(OUT/'score-original.wav',SR,(audio*32767).astype(np.int16))
print('Original score: 120 BPM, 30 bars, 60 seconds',flush=True)
