"""Non-destructive staged and exploded previews of the real OCP PSU BRep geometry."""
import json
from pathlib import Path
import adsk
import adsk.core
import adsk.fusion
from stage_rules import stage_for, validate_stage
GROUP='FabiqPSU'
GRAPHICS_ID='fabiq.exploded.preview'

def get(d,key,default=None):
    a=d.rootComponent.attributes.itemByName(GROUP,key)
    return json.loads(a.value) if a else default

def put(d,key,value):d.rootComponent.attributes.add(GROUP,key,json.dumps(value))
def enabled(d):return get(d,'staged_mode',True)
def current(d):return get(d,'stage',1)
def is_exploded(d):return get(d,'exploded',False)

def visibility(d,n):
    if is_exploded(d):
        for o in d.rootComponent.occurrences:o.isLightBulbOn=False
    else:
        for o in d.rootComponent.allOccurrences:o.isLightBulbOn=stage_for(o.fullPathName)<=n

def show_stage(d,n):
    n=validate_stage(n);collapse(d)
    put(d,'staged_mode',True);put(d,'stage',n);visibility(d,n)
    import psu_ops
    psu_ops.prepare(d)
    leaves=[o for o in d.rootComponent.allOccurrences if o.bRepBodies.count]
    failed=[o.fullPathName for o in leaves if o.isLightBulbOn!=(stage_for(o.fullPathName)<=n)]
    put(d,'stage_verification',{'stage':n,'checked':len(leaves),'errors':failed})
    if failed:raise RuntimeError('Stage visibility verification failed.')
    return f'Stage {n} of 5 ready. Assembly and snapshot refreshed.'

def matrices(d):return {o.fullPathName:o.transform2.asArray() for o in d.rootComponent.allOccurrences}
def bounds(d):
    result={}
    for o in d.rootComponent.allOccurrences:
        if o.bRepBodies.count:
            b=o.boundingBox;result[o.fullPathName]=[b.minPoint.x,b.minPoint.y,b.minPoint.z,b.maxPoint.x,b.maxPoint.y,b.maxPoint.z]
    return result

def collapse(d):
    for group in list(d.rootComponent.customGraphicsGroups):
        if group.id==GRAPHICS_ID:group.deleteMe()
    saved=get(d,'original_transforms',{})
    if saved:
        actual=matrices(d)
        error=max([abs(a-b) for key,value in saved.items() for a,b in zip(value,actual[key])]+[0])
        reference=get(d,'original_bounds',{});actual_bounds=bounds(d)
        geometry_error=max([abs(a-b) for key,value in reference.items() for a,b in zip(value,actual_bounds[key])]+[0])
        if max(error,geometry_error)>1e-6:raise RuntimeError('Assembly changed while Preview was open. Restore the component positions before editing.')
        put(d,'collapse_verified',True);put(d,'collapse_geometry_error_cm',geometry_error)
    put(d,'exploded',False);put(d,'original_transforms',{});put(d,'original_bounds',{});put(d,'preview_annotations',[])
    visibility(d,current(d))

def offset(path):
    p=path.upper();stage=stage_for(path)
    if stage==2:key='cover'
    elif stage==3:key='latch'
    elif stage==4:key='fasteners'
    elif stage==5:key='fan'
    elif 'PSU_BASE_' in p:key='baseplate'
    else:key='electronics'
    config=json.loads((Path.home()/'Library/Application Support/Threadline/config.json').read_text())
    data=json.loads((Path(config['project'])/'data/product-family.json').read_text())['explodeOffsets'][key]
    direction=data['direction'];length=sum(x*x for x in direction)**.5
    delta=[x/length*data['distance_cm'] for x in direction] if length else [0,0,0]
    if key=='fasteners':delta[0]=-8 if ':1' in p.split('+')[-1] else 8;delta[2]=8
    return delta

def explode(d,on):
    collapse(d)
    if on:
        if current(d)!=5:raise ValueError('Complete the five build stages before exploding the assembly.')
        put(d,'original_transforms',matrices(d));put(d,'original_bounds',bounds(d))
        graphics=d.rootComponent.customGraphicsGroups.add();graphics.id=GRAPHICS_ID;graphics.isSelectable=False
        done=get(d,'applied',[]);manager=adsk.fusion.TemporaryBRepManager.get();count=0
        try:
            for o in d.rootComponent.allOccurrences:
                stage=stage_for(o.fullPathName)
                approved=any(action in done for action in {2:['vent'],3:['latch'],4:['source'],5:['fan']}.get(stage,[]))
                for body in o.component.bRepBodies:
                    if not body.isSolid:continue
                    # Copy the current edited BRep, place it in assembly coordinates,
                    # then offset only its native Fusion preview representation.
                    copy=manager.copy(body);manager.transform(copy,o.transform2)
                    obj=graphics.addBRepBody(copy)
                    move=adsk.core.Matrix3D.create();move.translation=adsk.core.Vector3D.create(*offset(o.fullPathName));obj.transform=move
                    if approved:obj.color=adsk.fusion.CustomGraphicsSolidColorEffect.create(adsk.core.Color.create(125,85,220,255))
                    elif body.appearance:obj.color=adsk.fusion.CustomGraphicsAppearanceColorEffect.create(body.appearance)
                    obj.isSelectable=False;count+=1
            put(d,'exploded',True);put(d,'preview_body_count',count);visibility(d,5)
        except Exception:
            graphics.deleteMe();put(d,'exploded',False);visibility(d,5);raise
    import psu_ops
    psu_ops.prepare(d)
    annotations(d)
    return f'Exploded {get(d,"preview_body_count",0)} real PSU bodies in Preview.' if on else 'Collapsed the PSU. Original transforms and geometry verified exactly.'

def annotations(d):
    if not is_exploded(d):return
    vp=adsk.core.Application.get().activeViewport;done=get(d,'applied',[]);labels=[]
    for action,needle,name,saving in [('vent','PSU_COVER_','Shared cover','$172,800 / yr'),('latch','PSU_LATCH_','Shared latch','$108,000 / yr'),('source','M3X9','Contract fasteners','$7,200 / yr'),('fan','IMPELLER_','Sourced fan','$7,824 / yr')]:
        if action not in done:continue
        for o in d.rootComponent.allOccurrences:
            if needle in o.component.name and o.bRepBodies.count:
                bb=o.boundingBox;delta=offset(o.fullPathName)
                p=adsk.core.Point3D.create((bb.minPoint.x+bb.maxPoint.x)/2+delta[0],(bb.minPoint.y+bb.maxPoint.y)/2+delta[1],(bb.minPoint.z+bb.maxPoint.z)/2+delta[2]);xy=vp.modelToViewSpace(p)
                if action=='fan':saving=f"${get(d,'fan_plan',{}).get('saving',.652)*12000:,.0f} / yr"
                x,y={'vent':(.60,.18),'latch':(.25,.59),'source':(.34,.34),'fan':(.39,.84)}[action]
                labels.append({'id':action,'name':name,'saving':saving,'x':x,'y':y});break
    put(d,'preview_annotations',labels)
