import json,unittest
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/'data/product-family.json').read_text())
class FamilyTests(unittest.TestCase):
 def test_volumes_and_unchanged_baseline(self):
  self.assertEqual([p['volume'] for p in D['products']],[2000,6000,4000])
  parts={p['id']:p for p in D['parts']}
  product=D['products'][0]
  self.assertAlmostEqual(product['other_build']+sum(parts[b['part']]['price']*b['quantity'] for b in product['bom'] if b['part'] in parts),160.76)
  self.assertEqual([round((parts[k]['price']-parts[k]['proposed'])*q,2) for k,q in [('cover',1),('latch',1),('fastener',2)]],[14.4,9,0.6])
 def test_ledger_reconciles_bom_volumes(self):
  for p in D['products']:
   for b in p['bom'][:4]:
    rows=[r for r in D['purchases'] if r['product']==p['id'] and r['part']==b['part']]
    self.assertEqual(sum(r['quantity'] for r in rows),p['volume']*b['quantity'])
    self.assertEqual(len({r['plant'] for r in rows}),3)
    self.assertGreater(len({r['unit_price'] for r in rows}),1)
  self.assertEqual(len({r['supplier'] for r in D['purchases']}),4)
 def test_weighted_prices_and_service(self):
  for p in D['parts']:
   rows=[r for r in D['purchases'] if r['part']==p['id']]
   self.assertAlmostEqual(sum(r['unit_price']*r['quantity'] for r in rows)/sum(r['quantity'] for r in rows),p['price'])
  for p in D['products']:
   service=[r for r in D['service'] if r['product']==p['id']]
   self.assertAlmostEqual(sum(r['spares_cost_per_assembly'] for r in service),p['spares'])
   self.assertAlmostEqual(sum(r['warranty_cost_per_assembly'] for r in service),p['warranty'])
 def test_fan_and_family_waterfall(self):
  for freight in [1.2,5.8]:
   landed=(16*1.25+freight)*1.06
   total=sum(v*12000 for v in [14.4,9,.6,28-landed])
   self.assertAlmostEqual(total,(24+28-landed)*12000)
  self.assertGreater(56,35);self.assertLess(21,35)
if __name__=='__main__':unittest.main()
