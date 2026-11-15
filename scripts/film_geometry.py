"""Tessellate the real baseline/reviewed STEP solids for the launch film.
Run with the bundled FreeCAD Python and its lib directory on PYTHONPATH.
"""
import json
from pathlib import Path
import FreeCAD
import Part

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'recordings/launch-film/geometry'
inspection = json.loads((Path.home()/'Library/Application Support/Threadline/psu-inspection.json').read_text())
known = [(r['component'], b) for r in inspection['rows'] for b in r['bodies'] if b['solid']]
source = ROOT/'exports/32e4a79e-a2e7-44e6-b2cf-e051fc5f99fe'
for variant, filename in [('baseline','PSU-original-baseline.step'), ('reviewed','PSU-fabiq-reviewed.step')]:
    shape = Part.read(str(source/filename))
    result=[]
    for i, solid in enumerate(shape.Solids):
        bb=solid.BoundBox
        bounds=[bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax]
        name, _ = min(known,key=lambda pair:sum((a-b*10)**2 for a,b in zip(bounds,pair[1]['min_cm']+pair[1]['max_cm'])))
        points, faces=solid.tessellate(.15)
        result.append({'name':name,'vertices':[[p.z/100,p.x/100,p.y/100] for p in points],'faces':faces,'bounds':bounds})
    (OUT/(variant+'.json')).write_text(json.dumps(result,separators=(',',':')))
    print(variant,len(result),'solids',sum(len(r['faces']) for r in result),'triangles',flush=True)
