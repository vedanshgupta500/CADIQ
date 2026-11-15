"""Original instrumental score for the recorded fabiq walkthrough."""
import math,wave,array,random,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'recordings/edit'
SR=22050;DURATION=58;N=SR*DURATION
left=array.array('f',[0])*N;right=array.array('f',[0])*N
random.seed(18)
def note(midi,start,duration,amp,pan=0,kind='piano'):
 f=440*2**((midi-69)/12);offset=int(start*SR);count=min(int(duration*SR),N-offset)
 if count<=0:return
 gl=math.sqrt((1-pan)/2);gr=math.sqrt((1+pan)/2)
 for j in range(count):
  t=j/SR
  if kind=='pad':
   env=min(1,t/.6)*min(1,(duration-t)/1.1)
   v=(math.sin(2*math.pi*f*t)+.24*math.sin(2*math.pi*f*1.002*t)+.12*math.sin(2*math.pi*f*2*t))*env*.6
  elif kind=='bass':v=math.sin(2*math.pi*f*t)*math.exp(-t*2)*min(1,t/.025)
  else:
   env=(1-math.exp(-t*80))*math.exp(-t*2.2)
   v=(math.sin(2*math.pi*f*t)+.24*math.sin(2*math.pi*f*2*t)*math.exp(-t*2)+.1*math.sin(2*math.pi*f*3*t)*math.exp(-t*5))*env
  left[offset+j]+=v*amp*gl;right[offset+j]+=v*amp*gr
beat=60/104;chord_duration=8*beat
chords=[[62,66,69,73],[57,61,64,69],[59,62,66,69],[55,59,62,66]]
for index,start in enumerate(i*chord_duration for i in range(13)):
 chord=chords[index%4] if start<53 else chords[0]
 for k,midi in enumerate(chord):note(midi-12,start,min(chord_duration+1.2,58-start),.038,(k-1.5)*.4,'pad')
 note(chord[0]-24,start,chord_duration,.075,0,'bass')
 for step in range(16):
  when=start+step*beat/2
  if when>=56:break
  pitch=chord[[0,2,1,3,2,1,2,3][step%8]]+12
  amp=(.026 if when<14 else .038)*(1 if step%4==0 else .78)
  note(pitch,when,2.4,amp,(-.35 if step%2 else .35))
 # Sparse, rising melody at the family reveal; resolves gently.
 if start>=18 and start<50:
  for step,pitch in [(0,chord[2]+12),(3,chord[3]+12),(6,chord[1]+24)]:note(pitch,start+step*beat,2.5,.018,.15)
for b in range(int(55/beat)):
 start=b*beat
 if start<14:continue
 off=int(start*SR)
 # Soft low pulse; no harsh transient under speech.
 for j in range(min(int(.22*SR),N-off)):
  t=j/SR;v=math.sin(2*math.pi*(52*t+12*.03*(1-math.exp(-t/.03))))*math.exp(-t*24)*.035
  left[off+j]+=v;right[off+j]+=v
 if b%2:
  for j in range(min(int(.09*SR),N-off)):
   t=j/SR;v=random.uniform(-1,1)*math.exp(-t*70)*.006
   left[off+j]+=v;right[off+j]+=v
# A short stereo room echo adds depth without competing with narration.
for delay,gain in [(.173,.18),(.347,.11)]:
 offset=int(delay*SR)
 for i in range(N-1,offset,-1):
  left[i]+=right[i-offset]*gain;right[i]+=left[i-offset]*gain
samples=array.array('h')
for i in range(N):
 t=i/SR;fade=min(1,t/2,(58-t)/2.5)
 samples.extend([int(max(-1,min(1,left[i]*fade))*32767),int(max(-1,min(1,right[i]*fade))*32767)])
path=OUT/'original-instrumental.wav'
with wave.open(str(path),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(samples.tobytes())
print('Original score:',path,flush=True)
