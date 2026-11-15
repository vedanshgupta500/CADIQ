"""Read-only tessellation of the linked solids for fabiq's independent 3D view."""
import hashlib
import json
from pathlib import Path
import adsk.fusion
from stage_rules import stage_for

ROOT = Path.home()/'Library/Application Support/Threadline'

def export(d):
    ident=d.parentDocument.creationId
    occurrences=list(d.rootComponent.allOccurrences)
    signature=[]
    for o in occurrences:
        signature.append([o.fullPathName,list(o.transform2.asArray()),[(b.name,round(b.volume,8),b.faces.count) for b in o.component.bRepBodies if b.isSolid]])
    revision=hashlib.sha256(json.dumps(signature).encode()).hexdigest()
    path=ROOT/('mesh-'+ident+'.json')
    attr=d.rootComponent.attributes.itemByName('FabiqPSU','mesh_revision')
    if attr and attr.value==revision and path.exists():return
    bodies=[]
    for o in occurrences:
        name=o.component.name;stage=stage_for(o.fullPathName);m=o.transform2.asArray()
        action='vent' if 'FB_V3_PSU_COVER_' in name else 'latch' if 'FB_V3_PSU_LATCH_' in name else 'source' if 'M3X9' in name.upper() else 'fan' if stage==5 else ''
        for body in o.component.bRepBodies:
            if not body.isSolid:continue
            calc=body.meshManager.createMeshCalculator()
            calc.setQuality(adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh)
            mesh=calc.calculate()
            if not mesh:raise RuntimeError('Unable to tessellate '+name)
            vertices=[];normals=[]
            coords=mesh.nodeCoordinatesAsDouble;ns=mesh.normalVectorsAsDouble
            for i in range(0,len(coords),3):
                x,y,z=coords[i:i+3]
                a=m[0]*x+m[1]*y+m[2]*z+m[3];b=m[4]*x+m[5]*y+m[6]*z+m[7];c=m[8]*x+m[9]*y+m[10]*z+m[11]
                vertices.extend([round(c/10,6),round(b/10,6),round(-a/10,6)])
                x,y,z=ns[i:i+3]
                a=m[0]*x+m[1]*y+m[2]*z;b=m[4]*x+m[5]*y+m[6]*z;c=m[8]*x+m[9]*y+m[10]*z
                normals.extend([round(c,6),round(b,6),round(-a,6)])
            bodies.append({'name':name,'path':o.fullPathName,'stage':stage,'action':action,'vertices':vertices,'normals':normals,'indices':list(mesh.nodeIndices)})
    payload={'version':1,'document_id':ident,'revision':revision,'bodies':bodies}
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(payload,separators=(',',':')));tmp.replace(path)
    d.rootComponent.attributes.add('FabiqPSU','mesh_revision',revision)
