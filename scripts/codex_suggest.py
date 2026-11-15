#!/usr/bin/env python3
"""User-triggered Codex CLI harness. Uses existing ChatGPT login, never reads tokens."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
FIXTURE = {
 'vent': {'part':'FB_V3_PSU_COVER_','qty':1,'current_price':54,'proposed_price':39.6,'edit':'Cut twelve large ventilation slots across two-thirds of the cover','evidence':'PIR-1042'},
 'latch': {'part':'FB_V3_PSU_LATCH_','qty':1,'current_price':17,'proposed_price':8,'edit':'Cut a 4 mm access bore in the existing latch','evidence':'MAP-008; M-2042'},
 'fan': {'part':'FAN-80-48V-DOM','qty':1,'current_price':28,'proposed_price':27.348,'edit':'Record air freight sourcing plan with 25 percent tariff; retain geometry','evidence':'RFQ-8048; day 21 arrival before day 35 build'},
 'source': {'part':'90236A120__M3X9_TORX_FLAT_','qty':2,'current_price':0.48,'proposed_price':0.18,'edit':'Update purchasing identity to FST-M3-9-CONTRACT; retain geometry','evidence':'INV-2208; material M-4010'}
}
SCHEMA = {'type':'object','properties':{
 'recommendation':{'type':'string'},'evidence':{'type':'string'},
 'saving_per_shelf':{'type':'number'},'annual_saving':{'type':'number'},
 'engineering_review':{'type':'string'},'action':{'type':'string','enum':['vent','latch','source','fan']},
 'code_preview':{'type':'string'}},'required':['recommendation','evidence','saving_per_shelf','annual_saving','engineering_review','action','code_preview'],'additionalProperties':False}

def main():
 action = sys.argv[1] if len(sys.argv)>1 else 'vent'
 if action not in FIXTURE:
  raise ValueError('Unknown suggestion')
 cli = shutil.which('codex') or str(Path.home()/'.local/bin/codex')
 prompt = f'''You are fabiq, a design-time BOM-to-spend assistant. Analyze this explicitly synthetic hackathon fixture: {json.dumps(FIXTURE[action])}.
Explain the BOM to SAP/material identity join and the portfolio/service part reuse opportunity when relevant. Use only the supplied evidence. Production volume is 12000 family assemblies/year. Do not claim fit, load, reliability, or supplier qualification is verified. Calculate (current_price-proposed_price)*qty and annual savings. Return action {action!r}. code_preview is a short display-only Fusion Python plan for the specified edit. Do not mention old tl_floor or tl_bracket parameters. Actual changes use the app's mapped PSU operations and are bound to a selected document ID; do not propose arbitrary execution. Use normal product terminology in the response: cite record IDs without the prefix Synthetic, and omit demo or test-environment labels. No tools, no file reads, no shell commands, no changes: reason only from this prompt and return the requested JSON.'''
 with tempfile.TemporaryDirectory(prefix='threadline-codex-') as temp:
  schema = Path(temp)/'schema.json'; output = Path(temp)/'result.json'
  schema.write_text(json.dumps(SCHEMA))
  command = [cli,'exec','--ignore-user-config','--ephemeral','--skip-git-repo-check','--sandbox','read-only','--output-schema',str(schema),'-o',str(output),'-C',temp,prompt]
  env = os.environ.copy()
  env.pop('OPENAI_API_KEY',None)
  result = subprocess.run(command, capture_output=True, text=True, timeout=180, env=env)
  if result.returncode or not output.exists():
   raise RuntimeError(result.stderr[-1500:] or 'Codex produced no result; check codex login status')
  value = json.loads(output.read_text())
  fixture = FIXTURE[action]
  expected = (fixture['current_price']-fixture['proposed_price'])*fixture['qty']
  if value['action'] != action or abs(value['saving_per_shelf']-expected)>0.005 or abs(value['annual_saving']-expected*12000)>0.01:
   raise ValueError('Model result failed deterministic savings/action validation')
  print(json.dumps(value))
if __name__ == '__main__':
 try:
  main()
 except Exception as error:
  print(str(error),file=sys.stderr)
  sys.exit(1)
