"""Edit actual app captures into a 58-second music-only side-by-side demo."""
from pathlib import Path
import subprocess,json,sys
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'recordings/edit';RAW=ROOT/'recordings/raw/recording.mp4'
FONT='/System/Library/Fonts/Supplemental/Arial.ttf'
def run(args): subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def probe(p):return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(p)]).decode().split('"duration": "')[1].split('"')[0])
# Timing edits compress real export waits; no substitute CAD geometry is rendered.
scenes=[
 ('intro',6,26,5,'1470:860:0:75','before','Connected engineering. Shared purchasing evidence.','12,000 annual builds  |  3 plants  |  4 suppliers', 'Fabiq connects engineering decisions to purchasing evidence across a twelve thousand unit product family.'),
 ('review',8,41.5,3,'1145:720:303:234','before','Reuse the existing vented cover.','Current $54.00  →  proposed $39.60  |  99% match', 'This shared cover costs fifty four dollars. The existing vented standard costs thirty nine sixty, supported by plant pricing and where used data.'),
 ('approve-start',2,45,1,'1145:720:303:234','before','Approve in fabiq. Edit the real solid in Fusion.','Original imported STEP  →  12-slot grille  |  export wait condensed',''),
 ('approve-done',4,70,2,'1145:720:303:234','after','Approve in fabiq. Edit the real solid in Fusion.','Original imported STEP  →  12-slot grille  |  revised STEP exported',''),
 ('family',8,82,4,'780:480:345:254','after','One shared cover. $172,800 annual family saving.','3 kW: $28,800  |  5.5 kW: $86,400  |  BBU: $57,600','The fourteen dollar forty saving scales to one hundred seventy two thousand eight hundred dollars across three products.'),
 ('sea',10,116,6,'820:740:325:124','after','A $16 quote is not a $16 decision.','25% tariff + freight + expected defects  |  sea misses the next build','The cheaper fan quote becomes twenty two forty seven after tariff, freight and defects. But sea freight misses the next build.'),
 ('air',8,126,6,'820:740:325:124','after','Air makes the build. The savings shrink.','56-day sea → 21-day air  |  $27.35 landed  |  $0.65 saving per unit','Air freight arrives in time, but landed cost rises to twenty seven thirty five. Unit savings shrink to sixty five cents.'),
 ('tariff',4,None,None,'820:740:325:124','after','Change tariff assumptions. Recalculate live.','20% tariff scenario  |  air freight  |  $26.50 expected landed cost','Adjust tariffs live to test the decision.'),
 ('portfolio',8,None,None,None,'after','From CAD change to portfolio impact.','$295,824 annual opportunity  |  reuse + consolidation + harmonization + re-sourcing','Four savings levers total two hundred ninety five thousand eight hundred twenty four dollars, alongside true cost and annual spend for every product.')
]
for i,(name,duration,start,source_duration,crop,left,title,subtitle,narration) in enumerate(scenes):
 if '--tariff-only' in sys.argv and name != 'tariff': continue
 if '--audio-only' in sys.argv: continue
 if '--captions-only' in sys.argv and i not in (1,5,7): continue
 print('Rendering',name,flush=True)
 (OUT/f'{name}-title.txt').write_text(title);(OUT/f'{name}-sub.txt').write_text(subtitle)
 args=['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-i',str(OUT/f'fusion-{left}.png')]
 if start is None:args+=['-loop','1','-i',str(OUT/('tariff20.png' if name=='tariff' else 'portfolio.png'))]
 else:args+=['-ss',str(start),'-t',str(source_duration),'-i',str(RAW)]
 right=(f'crop={crop},' if crop else '')+'scale=1584:1128:force_original_aspect_ratio=decrease,pad=1584:1128:(ow-iw)/2:(oh-ih)/2:color=white,setsar=1,fps=30'
 if start is not None:right+=f',tpad=stop_mode=clone:stop_duration={duration}'
 # Left pane retains native Autodesk UI and actual B-rep geometry before/after.
 filters=f'''color=c=0xf2f4f8:s=2560x1440:r=30:d={duration}[bg];
 [0:v]scale=864:1060:force_original_aspect_ratio=decrease,pad=864:1128:(ow-iw)/2:(oh-ih)/2:color=0x252d39,setsar=1,fps=30[l];
 [1:v]{right}[r];
 [bg][l]overlay=24:130[b1];[b1][r]overlay=952:130[b2];
 [b2]drawtext=fontfile={FONT}:text='fabiq  /  ENGINEERING TO PORTFOLIO':x=30:y=25:fontsize=32:fontcolor=0x111b2b,
 drawtext=fontfile={FONT}:text='AUTODESK FUSION  •  OCP ORv3 PSU':x=30:y=90:fontsize=22:fontcolor=0x49596c,
 drawtext=fontfile={FONT}:text='FABIQ  •  APPROVALS + SPEND INTELLIGENCE':x=952:y=90:fontsize=22:fontcolor=0x49596c,
 drawtext=fontfile={FONT}:text='{'ORIGINAL SOLID' if left=='before' else 'APPROVED GRILLE  /  REVIEWED STEP'}':x=45:y=1205:fontsize=22:fontcolor=white,
 drawbox=x=0:y=1278:w=2560:h=162:color=0x111b2b:t=fill,
 drawtext=fontfile={FONT}:textfile={OUT/name}-title.txt:expansion=none:x=40:y=1298:fontsize=38:fontcolor=white,
 drawtext=fontfile={FONT}:textfile={OUT/name}-sub.txt:expansion=none:x=40:y=1354:fontsize=25:fontcolor=0xd6deea,
 drawtext=fontfile={FONT}:text='Recorded app views  •  export waits condensed':x=1900:y=37:fontsize=19:fontcolor=0x566478[v]'''
 args+=['-filter_complex',filters,'-map','[v]','-t',str(duration),'-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','4',str(OUT/f'scene-{i:02}.mp4')]
 try:run(args)
 except subprocess.CalledProcessError as e: print(e.stderr.decode());raise
# Final audio is exclusively the original instrumental score: no microphone,
# screen audio, or narration is included.
(OUT/'video-list.txt').write_text('\n'.join(f"file '{OUT/f'scene-{i:02}.mp4'}'" for i in range(len(scenes))))
run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(OUT/'video-list.txt'),'-c','copy',str(OUT/'picture.mp4')])
score=OUT/'original-instrumental.wav'
if not score.exists():
 subprocess.run(['python3',str(ROOT/'scripts/score_demo.py')],check=True)
final=ROOT/'recordings/fabiq-demo-58s.mp4'
run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(OUT/'picture.mp4'),'-i',str(score),'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-20:LRA=9:TP=-2','-c:a','aac','-b:a','192k','-ar','48000','-t','58','-movflags','+faststart',str(final)])
print('FINAL',final,'duration',probe(final),flush=True)
