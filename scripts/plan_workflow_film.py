"""Resolve actual UI action timestamps against matched native capture readbacks."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];RAW=ROOT/'recordings/workflow-take'
frames=[json.loads(l) for l in (RAW/'frames.jsonl').read_text().splitlines()]
events=[json.loads(l) for l in (RAW/'interaction-events.jsonl').read_text().splitlines()]
marks={m['label']:m for m in json.loads((RAW/'marks.json').read_text())}
events=[e for e in events if e['time']>=frames[0]['app']['time']]
def event(label,n=0):return [e for e in events if e['label']==label][n]
plan=[]
FULL=[0,.042,1,1];DETAIL=[.28,.57,1,1];PREVIEW=[0,.33,1,1]
def add(e,duration,title,chapter,xy,focus=FULL,note=None,command=True,poster=False):
 t=e['time'];at=min(.7,duration*.27)
 if command:
  records=[f for f in frames if f['app']['time']>=t-.25 and f['command']['action']==e['label']]
  if not records:raise RuntimeError('Missing action '+e['label'])
  ident=records[0]['command']['id']
  resolved=next(f for f in records if f['command']['id']==ident and f['result'] and f['result']['id']==ident and f['result']['ok'])
  end=max(resolved['app']['time'],resolved['cad']['time'])+1.2
 else:end=t+(3.3 if e['label'].startswith('preview.') else 1.1)
 mapping=[[0,t-.7],[at,t],[at+.2,t+.18],[min(duration-.25,at+.55),end],[duration,end+max(.3,duration-at-.55)]]
 shot={'duration':duration,'title':title,'chapter':chapter,'map':mapping,'clicks':[{'at':at,'xy':xy}],'focus':focus}
 if note:shot['note']=note
 if poster:shot['poster']=True
 plan.append(shot)
add(event('link'),3,'Link your design. Keep both tools in sync.','01 / CONNECT YOUR PROJECT',[.75,.246])
add(event('stage',0),2,'Build the next part. Find the portfolio match.','02 / DESIGN WITH YOUR BOMs',[.91,.455],focus=[0,.35,1,1])
add(marks['evidence'],2,'See the purchasing evidence behind the match.','02 / DESIGN WITH YOUR BOMs',[.4,.654],focus=DETAIL,command=False)
plan[-1]['map']=[[0,marks['cover.scroll']['time']-1.9],[.4,marks['cover.scroll']['time']-1.3],[.9,marks['evidence']['time']-.7],[1.35,marks['evidence']['time']],[1.6,marks['evidence']['time']+.8],[2,marks['evidence']['time']+1.4]]
plan[-1]['clicks'][0]['at']=1.35
plan[-1]['clicks'][0].update({'kind':'scroll','xy':[.7,.75]})
add(marks['ai'],2,'Ask AI to explain the engineering decision.','02 / DESIGN WITH YOUR BOMs',[.64,.958],focus=DETAIL,command=False)
add(event('vent',0),5,'Approve here. See the real change in Fusion.','03 / APPROVE + EDIT CAD',[.84,.911],focus=DETAIL,note='12 real slots  /  $172,800 per year')
add(event('undo'),2,'Undo restores the original component.','03 / KEEP CONTROL',[.9,.145],note='Original cover restored')
add(event('vent',1),2,'Approve again. The same edit is repeatable.','03 / KEEP CONTROL',[.84,.911],focus=DETAIL)
add(event('stage',1),1,'Add the latch. Reuse the existing standard.','04 / BUILD PART BY PART',[.91,.455])
add(event('latch'),4,'Inspect the actual 4 mm service bore.','04 / BUILD PART BY PART',[.84,.911],focus=DETAIL,note='Real latch cut  /  $108,000 per year')
add(event('stage',2),1,'Match both fasteners to the portfolio contract.','04 / BUILD PART BY PART',[.91,.455])
add(event('source'),3,'Carry purchasing identity into the CAD BOM.','04 / BUILD PART BY PART',[.84,.911],focus=DETAIL,note='2 fasteners  /  contract identity updated')
add(event('stage',3),1,'Evaluate the next sourcing decision.','05 / SOURCE FOR THE BUILD',[.91,.455])
add(marks['air'],2,'Air meets the build. Landed cost updates live.','05 / SOURCE FOR THE BUILD',[.525,.682],focus=[.30,.53,1,1],note='21 days  /  $27.35 landed',command=False)
add(event('fan'),3,'Approve the plan with the tradeoff in view.','05 / SOURCE FOR THE BUILD',[.84,.911],focus=DETAIL,note='Approved sourcing plan  /  geometry retained')
add(marks['bom'],3,'Trace the decision through BOM and spend.','06 / FOLLOW THE EVIDENCE',[.40,.532],focus=[0,.36,1,1],command=False)
plan[-1]['map']=[[0,marks['bom']['time']-.7],[.7,marks['bom']['time']],[.9,marks['bom']['time']+.2],[1.2,marks['bom']['time']+2],[2.5,marks['bom.scroll']['time']+1],[3,marks['bom.scroll']['time']+2]]
plan[-1]['clicks'].append({'at':2.1,'xy':[.7,.75],'kind':'scroll'})
add(marks['portfolio'],3,'See the impact across the product family.','06 / FOLLOW THE EVIDENCE',[.285,.532],focus=[0,.30,1,1],command=False,note='$295,824 annual family savings')
add(marks['activity'],2,'Every approval stays in the change history.','06 / FOLLOW THE EVIDENCE',[.51,.532],focus=[0,.36,1,1],command=False)
add(marks['preview'],3,'Open the complete assembly inside fabiq.','07 / REVIEW INSIDE THE APP',[.197,.532],focus=PREVIEW,command=False)
add(event('preview.explode'),4,'Explode in fabiq. Highlight the changed part.','07 / TEMPORARY VISUAL REVIEW',[.905,.444],focus=PREVIEW,command=False)
add(event('preview.color.Cyan'),3,'Change the highlight. Keep Fusion untouched.','07 / TEMPORARY VISUAL REVIEW',[.628,.498],focus=PREVIEW,command=False,poster=True)
add(event('preview.color.Amber'),2,'Only the selected component changes color.','07 / TEMPORARY VISUAL REVIEW',[.71,.498],focus=PREVIEW,command=False)
add(event('preview.clear'),2,'Clear the highlight with one click.','07 / TEMPORARY VISUAL REVIEW',[.83,.498],focus=PREVIEW,command=False)
add(event('preview.collapse'),2,'Collapse restores the assembly presentation.','07 / TEMPORARY VISUAL REVIEW',[.905,.444],focus=PREVIEW,command=False)
add(marks['final'],3,'Bring your knowledge into the next design.','FABIQ / DESIGN INTELLIGENCE',[.08,.361],focus=[0,.09,1,.58],command=False,note='4 approvals  /  $295,824 per year')
assert sum(s['duration'] for s in plan)==60
(RAW/'film-timeline.json').write_text(json.dumps(plan,indent=2))
print(len(plan),'shots;',sum(s['duration'] for s in plan),'seconds')
