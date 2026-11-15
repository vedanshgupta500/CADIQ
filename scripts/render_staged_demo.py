"""Assemble matched fabiq/Fusion window captures into an exactly 60-second film."""
import concurrent.futures,json,shutil,subprocess,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'recordings/v2-take';OUT=RAW/'render';OUT.mkdir(exist_ok=True)
FONT='/System/Library/Fonts/Supplemental/Arial.ttf';BOLD='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
shots=json.loads((RAW/'timeline.json').read_text())
assert sum(s['duration'] for s in shots)==60
assert not any('sped up' in s['caption'].lower() for s in shots)
def run(args):subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error']+args,check=True)
def render(s):
 ident=s['id'];duration=s['duration'];rate=s['count']/duration
 text=OUT/(ident+'.txt');text.write_text(s['caption'])
 # Both actual app windows remain in the frame for every shot. The Fusion crop
 # removes only the outer margin of the window; no CAD geometry is substituted.
 filters=(f"[0:v]crop=iw:ih-32:0:32,scale=900:970:force_original_aspect_ratio=decrease:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=1[app];"
          f"[1:v]crop=1300:1206:100:0,scale=950:880:flags=lanczos,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=1[cad];"
          f"color=c=0xf3f5fa:s=1920x1080:r=30:d={duration}[base];"
          f"[base][app]overlay=x=(950-overlay_w)/2:y=40[a];[a][cad]overlay=960:108[b];"
          f"[b]drawbox=x=949:y=34:w=2:h=954:color=0xd6dce8:t=fill,"
          f"drawtext=fontfile='{BOLD}':text='fabiq':fontcolor=0x101c30:fontsize=22:x=30:y=10,"
          f"drawtext=fontfile='{BOLD}':text='Autodesk Fusion':fontcolor=0x101c30:fontsize=22:x=980:y=56,"
          f"drawbox=x=0:y=1008:w=iw:h=72:color=0x101c30:t=fill,"
          f"drawtext=fontfile='{FONT}':textfile='{text}':expansion=none:fontcolor=white:fontsize=27:x=38:y=1030[v]")
 run(['-framerate',str(rate),'-i',str(RAW/(ident+'-app-%03d.png')),'-framerate',str(rate),'-i',str(RAW/(ident+'-cad-%03d.png')),'-filter_complex_threads','2','-filter_complex',filters,'-map','[v]','-t',str(duration),'-an','-c:v','libx264','-threads','3','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(OUT/(ident+'.mp4'))])
 print('Rendered',ident,flush=True)
selected=[s for s in shots if not os.getenv('FABIQ_RENDER_ONLY') or s['id'] in os.environ['FABIQ_RENDER_ONLY'].split(',')]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(render,selected))
listing=OUT/'concat.txt';listing.write_text(''.join("file '"+str(OUT/(s['id']+'.mp4'))+"'\n" for s in shots))
final=ROOT/'recordings/fabiq-demo-v2-60s.mp4'
run(['-f','concat','-safe','0','-i',str(listing),'-i',str(ROOT/'recordings/production/music.m4a'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-t','60','-movflags','+faststart','-metadata','title=fabiq | Staged PSU design and exploded Preview','-metadata','comment=Matched native app-window captures. Original instrumental soundtrack only.','-metadata','artist=fabiq',str(final)])
old=ROOT/'recordings/fabiq-demo-60s.mp4';archive=ROOT/'recordings/previous';archive.mkdir(exist_ok=True)
if old.exists() and not (archive/'fabiq-demo-v1-60s.mp4').exists():shutil.copyfile(old,archive/'fabiq-demo-v1-60s.mp4')
shutil.copyfile(final,old)
print(final,flush=True)
