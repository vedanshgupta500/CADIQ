import importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('stage_rules',ROOT/'fusion/ThreadlineBridge/stage_rules.py');rules=importlib.util.module_from_spec(spec);spec.loader.exec_module(rules)
D=json.loads((ROOT/'data/product-family.json').read_text())
class StageTests(unittest.TestCase):
 def test_stage_unlocks_are_incremental(self):
  self.assertEqual(rules.unlocked(1),[])
  self.assertEqual(rules.unlocked(3),['vent','latch'])
  self.assertEqual(rules.unlocked(5),['vent','latch','source','fan'])
  self.assertEqual([s['opportunityIds'] for s in D['stages']],[rules.STAGE_ACTIONS[n] for n in range(1,6)])
 def test_children_follow_cover_and_fan_assemblies(self):
  self.assertEqual(rules.stage_for('FB_V3_PSU_COVER__ASM:1+RIVET_2MM:1'),2)
  self.assertEqual(rules.stage_for('FB_V3_PSU_BASE__ASM:1+90236A120__M3X9_TORX_FLAT_:2'),4)
  self.assertEqual(rules.stage_for('FB_V3_PSU_BASE__ASM:1+FB_V3_PSU_LATCH_:1'),3)
  self.assertEqual(rules.stage_for('FFB0448EN-00EEY_1__ASM:1+IMPELLER_1__:1'),5)
  self.assertEqual(rules.stage_for('FB_V3_PSU_PCBA__ASM:1+PCB:1'),1)
 def test_invalid_stages_cannot_change_visibility(self):
  for n in [0,6,-1,True,2.5,'3',None]:
   with self.assertRaises(ValueError):rules.validate_stage(n)
 def test_fan_options_reconcile_to_required_totals(self):
  for name,total in [('sea',354336),('air',295824)]:
   option=D['fan']['options'][name]
   self.assertAlmostEqual((24+28-option['landed_cost'])*12000,total)
   self.assertEqual(option['ready_by_build'],option['lead_days']<=D['fan']['build_day'])
 def test_past_bom_products_and_geometry_counts(self):
  self.assertEqual([(p['volume'],p['location']) for p in D['products']],[(2000,'Texas'),(6000,'Mexico'),(4000,'Malaysia')])
  self.assertTrue(all(next(b['quantity'] for b in p['bom'] if b['part']=='fastener')==2 for p in D['products']))
if __name__=='__main__':unittest.main()
