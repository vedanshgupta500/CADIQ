"""Motion-designed fabiq film: real app captures, real CAD renders, 60s score."""
import sys,math,subprocess,json,time
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'recordings/launch-film';RAW=ROOT/'recordings/v2-take'
W,H=1920,1080;FPS=15
INK='#192136';MUTED='#677188';PURPLE='#6546df';GREEN='#26745b'
FONT='/System/Library/Fonts/Supplemental/Arial.ttf';BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
F={n:font(n) for n in [16,18,20,22,24,26,28,30,32,36,42,48,56,60,64,72,84,100]}
FB={n:font(n,True) for n in F}
def ease(x):x=max(0,min(1,x));return 1-(1-x)**3
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def text(im,xy,s,n=26,color=INK,b=False):ImageDraw.Draw(im).text(xy,s,font=(FB if b else F)[n],fill=color)
def box(im,xy,fill='white',r=22,outline=None,width=1):ImageDraw.Draw(im).rounded_rectangle(xy,r,fill=fill,outline=outline,width=width)
def pill(im,xy,s,fill='#eeebfd',color=PURPLE,n=20):
 f=FB[n];w=ImageDraw.Draw(im).textlength(s,font=f)+32;x,y=xy;box(im,(x,y,x+w,y+40),fill,20);text(im,(x+16,y+8),s,n,color,True)
@lru_cache(maxsize=48)
def card_shadow(w,h,r,alpha):
 sh=Image.new('RGBA',(w+100,h+100));ImageDraw.Draw(sh).rounded_rectangle((50,50,w+50,h+50),r,fill=(34,28,79,alpha));return sh.filter(ImageFilter.GaussianBlur(18))
def shadow(im,xy,r=24,alpha=30):
 x,y,x2,y2=xy;im.alpha_composite(card_shadow(round(x2-x),round(y2-y),r,alpha),(round(x)-50,round(y)-50))
captures={}
for ident,frame in [('01','000'),('03','000'),('04','011'),('06','009'),('08','006'),('11','001'),('12','006'),('16','000')]:captures[ident]=Image.open(RAW/f'{ident}-app-{frame}.png').convert('RGBA')
def native(ident,width=580,height=530,focus='full',zoom=1.0):
 return cached_native(ident,width,height,focus,round(zoom,2))
@lru_cache(maxsize=64)
def cached_native(ident,width,height,focus,zoom):
 src=captures[ident]
 if focus=='recommend':src=src.crop((438,930,1368,1560))
 elif focus=='approved':src=src.crop((438,897,1368,1485))
 elif focus=='metrics':src=src.crop((25,178,1367,790))
 elif focus=='fan':src=src.crop((438,900,1368,1515))
 else:src=src.crop((0,65,1396,1568))
 # Pans happen inside the live product panel; chrome remains legible.
 sw,sh=src.size;cw=sw/zoom;ch=sh/zoom
 src=src.crop(((sw-cw)/2,(sh-ch)*.2,(sw+cw)/2,(sh-ch)*.2+ch))
 src.thumbnail((width-28,height-64),Image.Resampling.LANCZOS)
 card=Image.new('RGBA',(width,height),(0,0,0,0));box(card,(0,0,width-1,height-1),'white',22,'#dce0eb')
 dr=ImageDraw.Draw(card)
 for i,c in enumerate(['#f3a59d','#edcd7d','#91cbb5']):dr.ellipse((18+i*17,18,27+i*17,27),fill=c)
 text(card,(88,13),'fabiq  /  Design intelligence',18,MUTED)
 card.alpha_composite(src,((width-src.width)//2,49))
 return card
def floating(im,card,x,y,angle=0,scale=1):
 if scale!=1:card=card.resize((round(card.width*scale),round(card.height*scale)),Image.Resampling.BICUBIC)
 # Perspective projection gives the interface a shallow, floating 3D plane.
 w,h=card.size;skew=22*math.sin(angle*.32+.4)
 dst=[(0,max(0,skew)),(w,max(0,-skew)),(w,h-max(0,-skew)),(0,h-max(0,skew))]
 src=[(0,0),(w,0),(w,h),(0,h)];matrix=[];values=[]
 for (dx,dy),(sx,sy) in zip(dst,src):
  matrix.extend([[dx,dy,1,0,0,0,-sx*dx,-sx*dy],[0,0,0,dx,dy,1,-sy*dx,-sy*dy]]);values.extend([sx,sy])
 coefficients=np.linalg.solve(np.array(matrix),np.array(values))
 card=card.transform((w,h),Image.Transform.PERSPECTIVE,coefficients,Image.Resampling.BICUBIC)
 if angle:card=card.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 shadow(im,(x+12,y+24,x+card.width-12,y+card.height-7),alpha=24)
 im.alpha_composite(card,(round(x),round(y)))
def bom_card(title,place,volume,part,matched=False):
 im=Image.new('RGBA',(650,165));box(im,(0,0,649,164),'#ffffff',22,'#dadfeb')
 text(im,(25,22),title,28,INK,True);text(im,(25,65),place+'  /  '+volume+' builds per year',22,MUTED)
 text(im,(25,111),part,20,GREEN if matched else MUTED,matched)
 if matched:pill(im,(485,22),'MATCH',n=18,fill='#e8f3ee',color=GREEN)
 return im
def recommendation(approved,t):
 im=Image.new('RGBA',(670,555));box(im,(0,0,669,554),'white',26,'#d9deeb')
 pill(im,(30,28),'FOUND IN PAST BOMs',n=18,fill='#e8f3ee',color=GREEN)
 text(im,(30,95),'Reuse the shared cover.',36,INK,True)
 text(im,(30,149),'FAB-PSU-CVR-V12   /   99% match',24,MUTED)
 dr=ImageDraw.Draw(im);dr.line((30,208,640,208),fill='#e3e6ef',width=2)
 text(im,(30,235),'CURRENT',18,MUTED,True);text(im,(345,235),'PROPOSED',18,PURPLE,True)
 text(im,(30,273),'$54.00',48,INK,True);text(im,(345,273),'$39.60',48,PURPLE,True)
 text(im,(30,349),'$14.40 / unit',28,GREEN,True);text(im,(30,390),'3 products. 12,000 annual builds.',24,MUTED)
 box(im,(30,455,640,524),GREEN if approved else PURPLE,16)
 label='Approved  /  STEP updated' if approved else 'Approve in Fusion'
 f=FB[26];tw=ImageDraw.Draw(im).textlength(label,font=f);text(im,((670-tw)/2,475),label,26,'white',True)
 return im
def cursor(im,x,y,pulse=0):
 if pulse>0:
  layer=Image.new('RGBA',im.size);ImageDraw.Draw(layer).ellipse((x-45*pulse,y-45*pulse,x+45*pulse,y+45*pulse),outline=(101,70,223,int(190*(1-pulse))),width=4);im.alpha_composite(layer)
 dr=ImageDraw.Draw(im);points=[(x,y),(x+1,y+35),(x+10,y+25),(x+19,y+42),(x+26,y+38),(x+17,y+22),(x+31,y+21)]
 dr.polygon(points,fill=INK,outline='white',width=2)
yy,xx=np.mgrid[0:H,0:W];glow=np.exp(-((xx-1420)**2/(760**2)+(yy-500)**2/(620**2)))
bg=np.empty((H,W,3),np.uint8)
for i,(base,delta) in enumerate([(249,-13),(250,-15),(253,-3)]):bg[:,:,i]=np.clip(base+delta*glow,0,255)
BASE=Image.fromarray(bg).convert('RGBA')
@lru_cache(maxsize=3)
def ground_shadow(gw):
 sh=Image.new('RGBA',(gw+120,240));ImageDraw.Draw(sh).ellipse((250,60,gw-60,130),fill=(53,45,103,20));return sh.filter(ImageFilter.GaussianBlur(35))
def render(t,geometry=None):
 im=BASE.copy();dr=ImageDraw.Draw(im)
 text(im,(75,43),'fabiq',42,INK,True);text(im,(235,57),'DESIGN INTELLIGENCE',18,MUTED,True)
 pill(im,(1550,44),'FUSION CONNECTED',n=16,fill='#e6f1eb',color=GREEN)
 # A thin edit progression links the film's chapters without a caption bar.
 for i in range(5):box(im,(75+i*355,1037,405+i*355,1041),PURPLE if t>i*12 else '#e2e5ed',2)
 sec=0 if t<8 else 1 if t<16 else 2 if t<30 else 3 if t<42 else 4
 captions=[('01 / THE NEXT DESIGN','Every component carries','a decision.'),('02 / YOUR EXISTING KNOWLEDGE','The answer may already','be in your BOMs.'),('03 / FROM INSIGHT TO ACTION','One approval.','A better component.'),('04 / THINK ACROSS THE FAMILY','Better decisions.','Part by part.'),('05 / THE COMPLETE PICTURE','One design.','Portfolio-wide impact.')]
 kicker,a,b=captions[sec]
 if t>=54:kicker,a,b='DESIGN FORWARD','Bring your knowledge','with you.'
 # Headline entrances follow the scene cuts.
 start=[0,8,16,30,42][sec] if t<54 else 54
 reveal=ease((t-start)/.65);dy=round(22*(1-reveal))
 text(im,(77,133+dy),kicker,18,PURPLE,True)
 text(im,(73,174+dy),a,56,INK,True);text(im,(73,236+dy),b,56,INK,True)
 # Actual 3D geometry remains visible alongside the product UI.
 gx,gy,gw=735,203,1180
 if 8<=t<16:gx,gy,gw=1050,340,850
 if 16<=t<22:gx,gy,gw=1070,360,800
 if geometry is None:
  geom=Image.open(OUT/'frames'/f'{min(899,int(t*15)):04}.png').convert('RGBA')
 else:geom=geometry.copy()
 if gw!=1180:geom=geom.resize((gw,round(820*gw/1180)),Image.Resampling.LANCZOS)
 # Grounding shadow gives the rendered hardware a suspended studio feel.
 im.alpha_composite(ground_shadow(gw),(gx-60,round(gy+680*(gw/1180)-60)))
 im.alpha_composite(geom,(gx,gy))
 if t<8:
  floating(im,native('01',540,555),91+16*math.sin(t*.28),350-10*math.sin(t*.3),angle=-2+t*.35)
  pill(im,(1120,920),'OCP ORv3  /  3 kW PSU',n=20)
  text(im,(95,942),'CAD + BOM + purchasing context',24,MUTED)
 elif t<16:
  u=t-8
  # Trace each historical BOM into the same cover; moving dots show the match.
  for j,sy in enumerate([420,610,805]):
   points=[]
   for k in range(70):
    q=k/69;points.append((760+365*q,sy+(650-sy)*smooth(q)))
   dr.line(points,fill='#d5cdf4',width=3)
   if u>j*.7:
    q=((u-j*.7)*.36)%1;px=760+365*q;py=sy+(650-sy)*smooth(q)
    dr.ellipse((px-6,py-6,px+6,py+6),fill=PURPLE)
  # A layered cascade of costed BOMs moves into a common match.
  floating(im,bom_card('5.5 kW PSU','Mexico','6,000','FAB-PSU-CVR-V12',u>1.3),90+14*math.sin(u*.3),350-15*ease(u),angle=2-u*.18)
  floating(im,bom_card('Battery backup unit','Malaysia','4,000','FAB-PSU-CVR-V12',u>2.6),123+35*(1-ease((u-.5)/.8)),533+14*math.sin(u*.3),angle=-2+u*.15)
  floating(im,bom_card('New 3 kW PSU','Texas','2,000','Shared cover identified',u>3.6),90+40*(1-ease((u-1)/.8)),729,angle=1-u*.1)
  if u>4:pill(im,(1090,840),'99% MATCH  /  3 PRODUCTS',n=22,fill='#e6f2ed',color=GREEN)
  text(im,(95,952),'Connect the next design to proven parts.',26,MUTED)
 elif t<22:
  u=t-16
  # Actual UI close-up under a floating match detail panel.
  floating(im,native('03',800,585,'recommend',1+u*.01),90-10*u,354,angle=1.5-u*.35)
  pill(im,(1050,845),'$54.00  →  $39.60',n=28)
  text(im,(96,956),'A recommendation with purchasing evidence.',26,MUTED)
 elif t<30:
  u=t-22;approved=t>=25
  floating(im,recommendation(approved,t),83,355+5*math.sin(u),angle=.7*math.sin(u*.3),scale=.91)
  if t<25.45:
   p=ease((t-23)/1.65);cx=370+200*p;cy=935-128*p
   cursor(im,cx,cy,max(0,(t-25)/.45))
  pill(im,(1070,927),'12-SLOT GRILLE  /  REVIEWED STEP' if approved else 'ORIGINAL COVER  /  IMPORTED STEP',n=20)
  text(im,(95,947),'$172,800',48,PURPLE,True);text(im,(365,966),'annual family saving',22,MUTED)
 elif t<42:
  which=0 if t<34 else 1 if t<38 else 2
  ident,heading,value,sub,detail=[('06','Standardize the latch.','$108,000','additional savings / year','Shared service-part standard'),('08','Use the portfolio contract.','$7,200','additional savings / year','M3 × 9 fasteners  /  2 per PSU'),('11','Source for the next build.','$7,824','additional savings / year','Air freight  /  21 days  /  $27.35 landed')][which]
  u=(t-[30,34,38][which])/4
  floating(im,native(ident,590,415,'approved' if which<2 else 'recommend',1+u*.035),90,365-8*u,angle=-1+2*u)
  text(im,(95,817),heading,30,INK,True);text(im,(95,866),value,48,PURPLE,True);text(im,(95,927),sub,22,MUTED)
  pill(im,(1000,947),detail,n=20)
 else:
  if t<54:
   floating(im,native('12',565,340,'metrics',1+.015*math.sin(t)),91,370+12*math.sin(t*.25),angle=-1.5+math.sin(t*.2))
   n=round(295824*ease((t-44)/2))
   text(im,(95,845),f'${n:,}',72,PURPLE,True)
   text(im,(99,932),'Annual family savings  /  4 approvals',24,MUTED)
   if t>47:pill(im,(1000,940),'66 SOLIDS  /  APPROVED PARTS IN PURPLE',n=18)
  else:
   floating(im,native('12',540,360,'metrics'),93,371,angle=-1)
   text(im,(95,767),'$295,824',84,PURPLE,True)
   text(im,(100,866),'Annual family savings',26,MUTED)
   text(im,(100,946),'fabiq',48,INK,True);text(im,(255,966),'From knowledge to better hardware.',22,MUTED)
 # Native Fusion context anchors the rendered view to the real engineering tool.
 text(im,(1500,1005),'AUTODESK FUSION  /  PSU',16,MUTED,True)
 # A quick shutter-like white dip masks the deliberate component shot changes.
 for cut in [8,16,22,30,34,38,42,54]:
  if 0<=t-cut<.14:
   overlay=Image.new('RGBA',im.size,(255,255,255,round(150*(1-(t-cut)/.14))));im.alpha_composite(overlay)
 return im.convert('RGB')

if '--preview' in sys.argv:
 for t in [2,12,19,24,27,32,36,40,48,57]:
  p=OUT/'frames'/f'{int(t*15):04}.png'
  fallback=OUT/f'preview-{min([2,24,27,32,36,40,48],key=lambda k:abs(k-t)):02}.png'
  im=render(t,Image.open(p if p.exists() else fallback).convert('RGBA'));im.save(OUT/f'layout-{t:02}.jpg',quality=92)
else:
 picture=OUT/'picture.mp4'
 cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-threads','4',str(picture)]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for f in range(900):
   path=OUT/'frames'/f'{f:04}.png'
   while not path.exists() or path.stat().st_size<1000:time.sleep(.3)
   # The renderer writes PNGs in place; wait for the next file before reading.
   while f<899 and not (OUT/'frames'/f'{f+1:04}.png').exists():time.sleep(.3)
   proc.stdin.write(render(f/FPS).tobytes())
   if f%60==0:print('EDIT',f,'/ 900',flush=True)
 finally:proc.stdin.close()
 if proc.wait():raise RuntimeError('Picture encoder failed')
 final=ROOT/'recordings/fabiq-product-film-60s.mp4'
 subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(picture),'-i',str(OUT/'score-original.wav'),'-map','0:v','-map','1:a','-vf','framerate=fps=30:interp_start=0:interp_end=255:scene=8','-af','loudnorm=I=-14:LRA=7:TP=-1.2','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-threads','4','-c:a','aac','-b:a','256k','-ar','48000','-t','60','-movflags','+faststart','-metadata','title=fabiq | Bring your knowledge with you','-metadata','artist=fabiq','-metadata','comment=Actual STEP-derived component animation and native fabiq UI captures. Original 120 BPM instrumental score.',str(final)],check=True)
 render(48).save(ROOT/'recordings/fabiq-product-film-poster.png')
 print(final,flush=True)
