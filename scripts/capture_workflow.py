"""Record matched native fabiq/Fusion windows through the Cua Driver capture API."""
import concurrent.futures,json,subprocess,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'recordings/workflow-take'
DRIVER='/Applications/CuaDriver.app/Contents/MacOS/cua-driver'
BRIDGE=Path.home()/'Library/Application Support/Threadline'
targets=[('app',int(sys.argv[1]),int(sys.argv[2])),('cad',int(sys.argv[3]),int(sys.argv[4]))]
OUT.mkdir(parents=True,exist_ok=True);(OUT/'STOP').unlink(missing_ok=True)
def capture(target,i):
 name,pid,window=target;path=OUT/f'{name}-{i:05}.png';start=time.time()
 args={'pid':pid,'window_id':window,'capture_mode':'vision','screenshot_out_file':str(path)}
 result=subprocess.run([DRIVER,'call','get_window_state',json.dumps(args)],capture_output=True,text=True,timeout=15)
 if result.returncode:raise RuntimeError(result.stderr or result.stdout)
 value=json.loads(result.stdout)
 return {'path':path.name,'time':(start+time.time())/2,'width':value['screenshot_width'],'height':value['screenshot_height']}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool,(OUT/'frames.jsonl').open('w') as log:
 start=time.monotonic();i=0
 while not (OUT/'STOP').exists() and time.monotonic()-start<1800:
  at=time.monotonic();pair=list(pool.map(lambda target:capture(target,i),targets))
  state=json.loads((BRIDGE/'fusion-state.json').read_text());doc=next(d for d in state['documents'] if d['id']==state['linked_id'])
  command=json.loads((BRIDGE/'command.json').read_text());result=BRIDGE/('result-'+command['id']+'.json')
  record={'index':i,'app':pair[0],'cad':pair[1],'document':doc,'command':command,'result':json.loads(result.read_text()) if result.exists() else None}
  log.write(json.dumps(record)+'\n');log.flush()
  if i%30==0:print('Captured',i,'matched frames',round(time.monotonic()-start,1),'seconds',flush=True)
  i+=1;time.sleep(max(0,.20-(time.monotonic()-at)))
print('Finished',i,'matched frames',flush=True)
