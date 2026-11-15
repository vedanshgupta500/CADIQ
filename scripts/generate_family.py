"""Deterministic illustrative purchasing ledger; no SAP connection."""
import calendar,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
plants=[{'id':'TX','name':'Texas','share':.25,'price_factor':.95},{'id':'MX','name':'Mexico','share':.5,'price_factor':1},{'id':'MY','name':'Malaysia','share':.25,'price_factor':1.05}]
suppliers=[{'id':'S01','name':'Midwest Precision','region':'US'},{'id':'S02','name':'Vector Components','region':'US'},{'id':'S03','name':'Morava Industrial','region':'EU'},{'id':'S04','name':'Pacific Motion','region':'Asia'}]
parts=[{'id':'cover','number':'FB-V3-PSU-COVER','name':'Top enclosure cover','price':54,'proposed':39.6,'mass':.44,'lead':28,'approved':['S01','S03'],'confidence':99}, {'id':'latch','number':'FB-V3-PSU-LATCH','name':'Service access latch','price':17,'proposed':8,'mass':.014,'lead':35,'approved':['S01','S03'],'confidence':98}, {'id':'fastener','number':'90236A120','name':'M3×9 Torx fastener','price':.48,'proposed':.18,'mass':.0012,'lead':21,'approved':['S01','S02','S03'],'confidence':100}, {'id':'fan','number':'FAN-80-48V-DOM','name':'80 mm cooling fan','price':28,'proposed':16,'mass':.09,'lead':14,'approved':['S02','S04'],'confidence':94}]
products=[]
for ident,name,volume,other,spares,warranty in [('psu3','3 kW PSU',2000,60.8,4.2,3.6),('psu55','5.5 kW PSU',6000,119.8,5.1,4.8),('bbu','Battery backup unit',4000,94.8,6.4,5.2)]:
 bom=[{'part':p['id'],'quantity':2 if p['id']=='fastener' else 1} for p in parts]
 # Costed mechanical / cooling scope; power electronics and battery cells excluded.
 bom += [{'part':ident+'-frame','quantity':1,'description':'Chassis and mounting hardware','unit_cost':round(other*.65,2)},{'part':ident+'-interfaces','quantity':1,'description':'Busbar interfaces and insulation','unit_cost':round(other*.35,2)}]
 products.append({'id':ident,'name':name,'volume':volume,'other_build':other,'spares':spares,'warranty':warranty,'bom':bom,'location':{'psu3':'Texas','psu55':'Mexico','bbu':'Malaysia'}[ident]})
purchases=[];service=[]
for product in products:
 for part in parts:
  qty=2 if part['id']=='fastener' else 1
  for plant in plants:
   annual=int(product['volume']*plant['share'])*qty
   for month in range(12):
    units=annual//12+(month<annual%12)
    purchases.append({'po':f"PO-{len(purchases)+10001}",'date':f'{2025 if month<2 else 2026}-{(month+10)%12+1:02d}-15','product':product['id'],'part':part['id'],'plant':plant['id'],'supplier':part['approved'][(month+plants.index(plant))%len(part['approved'])],'quantity':units,'unit_price':round(part['price']*plant['price_factor'],3)})
  service.append({'product':product['id'],'part':part['id'],'spare_units':round(product['volume']*qty*.025),'warranty_claims':round(product['volume']*.012),'spares_cost_per_assembly':product['spares']/4,'warranty_cost_per_assembly':product['warranty']/4})
data={'provenance':'Synthetic hackathon scenario. No live SAP, supplier quotations or validated engineering economics.','period':'2025-11-15 to 2026-11-14','scope':'Mechanical enclosure and cooling; excludes power electronics and battery cells','plants':plants,'suppliers':suppliers,'parts':parts,'products':products,'purchases':purchases,'service':service,'fan':{'domestic':28,'quote':16,'tariff':25,'sea_freight':1.2,'air_freight':5.8,'defect_rate':.06,'domestic_days':14,'sea_days':56,'air_days':21,'build_day':35}}
(ROOT/'data/product-family.json').write_text(json.dumps(data,indent=2)+'\n')
print(f'{len(purchases)} purchase lines; {len(service)} service records')

data['stages']=[{'id':1,'title':'Enclosure','componentNames':['FB_V3_PSU_BASE_','FB_V3_PSU_PCB_'],'opportunityIds':[]},{'id':2,'title':'Top cover','componentNames':['FB_V3_PSU_COVER_'],'opportunityIds':['vent']},{'id':3,'title':'Latch','componentNames':['FB_V3_PSU_LATCH_','LATCH_CAP_PWR_'],'opportunityIds':['latch']},{'id':4,'title':'Fasteners','componentNames':['90236A120__M3X9_TORX_FLAT_'],'opportunityIds':['source']},{'id':5,'title':'Fan','componentNames':['FFB0448EN-00EEY_1__ASM'],'opportunityIds':['fan']}]
data['explodeOffsets']={'cover':{'direction':[0,1,0],'distance_cm':18},'latch':{'direction':[-13,5,9],'distance_cm':16.55},'fasteners':{'direction':[0,1,0],'distance_cm':25},'fan':{'direction':[1,0,1],'distance_cm':17},'baseplate':{'direction':[0,-1,0],'distance_cm':9},'electronics':{'direction':[0,1,0],'distance_cm':0}}
data['fan']['options']={'sea':{'landed_cost':22.472,'lead_days':56,'ready_by_build':False,'annual_saving':66336},'air':{'landed_cost':27.348,'lead_days':21,'ready_by_build':True,'annual_saving':7824}}
data['fan']['next_build']='2026-12-06'
(ROOT/'data/product-family.json').write_text(json.dumps(data,indent=2)+'\n')
