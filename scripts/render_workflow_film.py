"""60s edited native-window workflow, with timestamped cursor/click sound cues."""
import bisect,json,math,subprocess,sys,shutil
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
ROOT=Path(__file__).resolve().parents[1];RAW=ROOT/'recordings/workflow-take';OUT=RAW/'edit';OUT.mkdir(exist_ok=True)
W,H,FPS=1920,1080,15
INK='#192136';PURPLE='#6546df';MUTED='#677188';GREEN='#26745b'
FONT='/System/Library/Fonts/Supplemental/Arial.ttf';BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
@lru_cache(maxsize=32)
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
def text(im,xy,s,n=24,c=INK,b=False):ImageDraw.Draw(im).text(xy,s,font=font(n,b),fill=c)
def box(im,xy,fill='white',r=18,outline=None):ImageDraw.Draw(im).rounded_rectangle(xy,r,fill=fill,outline=outline)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def pill(im,xy,s,c=PURPLE,bg='#eeebfd'):
 x,y=xy;w=ImageDraw.Draw(im).textlength(s,font=font(18,True))+28;box(im,(x,y,x+w,y+36),bg,18);text(im,(x+14,y+7),s,18,c,True)
frames=[json.loads(line) for line in (RAW/'frames.jsonl').read_text().splitlines()]
times=[max(f['app']['time'],f['cad']['time']) for f in frames]
plan=json.loads((RAW/'film-timeline.json').read_text())
assert abs(sum(s['duration'] for s in plan)-60)<1e-8
@lru_cache(maxsize=18)
def native(path):
 source=Image.open(RAW/path).convert('RGBA');result=Image.new('RGB',source.size,'white');result.paste(source,mask=source.getchannel('A'));return result
def frame_at(t):
 i=max(0,min(len(frames)-1,bisect.bisect_right(times,t)-1))
 return frames[i]
def source_time(shot,u):
 points=shot['map']
 for (a,x),(b,y) in zip(points,points[1:]):
  if u<=b:return x+(y-x)*max(0,(u-a)/(b-a))
 return points[-1][1]
@lru_cache(maxsize=1)
def backdrop():
 yy,xx=np.mgrid[0:H,0:W];g=np.exp(-((xx-1400)**2/760**2+(yy-520)**2/620**2));v=np.empty((H,W,3),np.uint8)
 for i,(base,delta) in enumerate([(249,-13),(250,-15),(253,-3)]):v[:,:,i]=np.clip(base+delta*g,0,255)
 im=Image.fromarray(v).convert('RGBA')
 for x,w in [(65,900),(995,860)]:
  shadow=Image.new('RGBA',im.size);ImageDraw.Draw(shadow).rounded_rectangle((x+6,273,x+w+6,981),22,fill=(40,30,80,30));im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(15)))
 return im
def cursor(im,x,y,pulse=0):
 if pulse>0:
  layer=Image.new('RGBA',im.size);r=13+31*pulse;ImageDraw.Draw(layer).ellipse((x-r,y-r,x+r,y+r),outline=(101,70,223,round(200*(1-pulse))),width=3);im.alpha_composite(layer)
 p=[(x,y),(x+1,y+33),(x+9,y+24),(x+17,y+39),(x+24,y+35),(x+16,y+21),(x+29,y+20)]
 ImageDraw.Draw(im).polygon(p,fill=INK,outline='white',width=2)
def panel(im,picture,x,y,w,h,crop):
 # Smooth pans/zooms use the actual native window pixels throughout.
 sx0,sy0,sx1,sy1=crop;part=picture.crop((sx0,sy0,sx1,sy1));part.thumbnail((w,h),Image.Resampling.LANCZOS)
 px=x+(w-part.width)//2;py=y+(h-part.height)//2
 im.alpha_composite(part.convert('RGBA'),(px,py))
 return lambda nx,ny:(px+(picture.width*nx-sx0)*part.width/(sx1-sx0),py+(picture.height*ny-sy0)*part.height/(sy1-sy0))
def render(shot,u,absolute):
 record=frame_at(source_time(shot,u));app=native(record['app']['path']);cad=native(record['cad']['path']);im=backdrop().copy();dr=ImageDraw.Draw(im)
 text(im,(75,40),'fabiq',42,INK,True);text(im,(235,55),'DESIGN INTELLIGENCE',18,MUTED,True)
 pill(im,(1545,42),'FUSION CONNECTED',GREEN,'#e6f1eb')
 text(im,(78,125),shot['chapter'],18,PURPLE,True);text(im,(74,165),shot['title'],48,INK,True)
 for x,w,label in [(65,900,'fabiq  /  Review + approve'),(995,860,'Autodesk Fusion  /  Linked PSU')]:
  box(im,(x,260,x+w,974),'white',22,'#dce0eb')
  for j,c in enumerate(['#f3a59d','#edcd7d','#91cbb5']):dr.ellipse((x+16+j*17,276,x+25+j*17,285),fill=c)
  text(im,(x+87,271),label,18,MUTED)
 # Crop values are fractions of each capture, interpolated as a camera move.
 p=smooth(min(1,u/max(.8,shot['duration']*.5)))
 full=(0,.042,1,1);focus=shot.get('focus',full);start=shot.get('start_focus',full)
 crop=tuple((a+(b-a)*p)*scale for a,b,scale in zip(start,focus,[app.width,app.height,app.width,app.height]))
 transform=panel(im,app,78,310,874,650,crop)
 cp=shot.get('cad_focus',[0,.032,1,1]);cadcrop=tuple(c*s for c,s in zip(cp,[cad.width,cad.height,cad.width,cad.height]))
 panel(im,cad,1008,310,834,650,cadcrop)
 # Click cues are anchored to native-window coordinates and actual action times.
 for event in shot.get('clicks',[]):
  at=event['at'];xy=event['xy'];delta=u-at
  if -.65<=delta<=.55:
   movement=smooth((delta+.65)/.65);nx=xy[0]-.10*(1-movement);ny=xy[1]+.07*(1-movement);cx,cy=transform(nx,ny)
   if 78<cx<950 and 310<cy<960:cursor(im,cx,cy,delta/.5 if 0<=delta<=.5 and event.get('kind')!='scroll' else 0)
 if shot.get('note'):pill(im,(1020,920),shot['note'])
 text(im,(78,995),shot.get('footer','BOM intelligence → approved change → linked CAD'),22,MUTED)
 for k in range(5):box(im,(75+k*355,1040,405+k*355,1044),PURPLE if absolute>=k*12 else '#e2e5ed',2)
 return im.convert('RGB')
def score():
 sr,a=read(ROOT/'recordings/launch-film/score-original.wav');a=a.astype(np.float32)/32768
 rng=np.random.default_rng(8);x=np.arange(int(sr*.045))/sr
 noise=sosfilt(butter(2,2000,'highpass',fs=sr,output='sos'),rng.normal(0,1,len(x)))
 click=(noise*np.exp(-x*170)*.45+np.sin(2*np.pi*1800*x)*np.exp(-x*220)*.22)
 position=0
 for shot in plan:
  for event in shot.get('clicks',[]):
   if event.get('kind')=='scroll':continue
   i=int((position+event['at'])*sr);n=min(len(click),len(a)-i)
   # A brief music dip makes each mouse click distinct.
   end=min(len(a),i+int(.12*sr));a[i:end]*=.76
   a[i:i+n]+=click[:n,None]*np.array([.65,.65])
  position+=shot['duration']
 a=np.clip(a,-.96,.96);write(OUT/'music-and-clicks.wav',sr,(a*32767).astype(np.int16))
if '--click-preview' in sys.argv:
 position=0
 for i,shot in enumerate(plan):
  for j,event in enumerate(shot.get('clicks',[])):
   render(shot,event['at']+.03,position+event['at']+.03).save(OUT/f'click-{i:02}-{j}.jpg',quality=94)
  position+=shot['duration']
elif '--preview' in sys.argv:
 position=0
 for i,shot in enumerate(plan):
  render(shot,shot['duration']*.65,position+shot['duration']*.65).save(OUT/f'shot-{i:02}.jpg',quality=92);position+=shot['duration']
else:
 subset='--range' in sys.argv
 start,end=(map(int,sys.argv[sys.argv.index('--range')+1:sys.argv.index('--range')+3]) if subset else (0,len(plan)))
 picture=OUT/(f'patch-{start:02}-{end:02}.mp4' if subset else 'picture.mp4')
 proc=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','15','-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-threads','4',str(picture)],stdin=subprocess.PIPE)
 position=0
 for i,shot in enumerate(plan):
  if i<start or i>=end:position+=shot['duration'];continue
  for f in range(round(shot['duration']*FPS)):proc.stdin.write(render(shot,f/FPS,position+f/FPS).tobytes())
  position+=shot['duration'];print('Edited',i,shot['title'],flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('Picture encode failed')
 score()
 if subset:print(picture,flush=True);sys.exit(0)
 final=ROOT/'recordings/fabiq-workflow-60s.mp4'
 subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(picture),'-i',str(OUT/'music-and-clicks.wav'),'-map','0:v','-map','1:a','-vf','framerate=fps=30:interp_start=0:interp_end=255:scene=8','-af','loudnorm=I=-14:LRA=7:TP=-1.5','-c:v','libx264','-preset','fast','-crf','18','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-t','60','-movflags','+faststart','-metadata','title=fabiq | From approval to Fusion','-metadata','comment=Matched native fabiq and Autodesk Fusion captures. Edited workflow with synchronized cursor and click cues. Original instrumental music.',str(final)],check=True)
 shutil.copyfile(final,ROOT/'recordings/fabiq-product-film-60s.mp4')
 poster=next(s for s in plan if s.get('poster'))
 render(poster,poster['duration']*.65,49).save(ROOT/'recordings/fabiq-workflow-poster.png')
 shutil.copyfile(ROOT/'recordings/fabiq-workflow-poster.png',ROOT/'recordings/fabiq-product-film-poster.png')
 print(final,flush=True)
