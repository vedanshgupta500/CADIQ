"""Mapped edits for the actual OCP PSU assembly, executed inside Fusion."""
import json
from pathlib import Path
import adsk.core
import adsk.fusion


def inspect_design(d):
    rows = []
    for o in d.rootComponent.allOccurrences:
        c = o.component
        bodies = []
        for b in o.bRepBodies:
            item = {'name':b.name}
            try:
                bb = b.boundingBox
                item.update({'solid':b.isSolid, 'faces':b.faces.count, 'token':b.entityToken,
                    'min_cm':[bb.minPoint.x,bb.minPoint.y,bb.minPoint.z],
                    'max_cm':[bb.maxPoint.x,bb.maxPoint.y,bb.maxPoint.z]})
                item['volume_cm3'] = b.physicalProperties.volume
            except Exception as e:
                item['error'] = str(e)
            bodies.append(item)
        rows.append({'path':o.fullPathName,'component':c.name,'part_number':c.partNumber,
                     'bodies':bodies,'children':c.occurrences.count})
    return {'document_id':d.parentDocument.creationId,'name':d.parentDocument.name,'rows':rows}


GROUP = 'FabiqPSU'
ROOT = Path.home() / 'Library/Application Support/Threadline'


def components(d):
    seen = set()
    for o in d.rootComponent.allOccurrences:
        key = o.component.id
        if key not in seen:
            seen.add(key)
            yield o.component


def mapped_body(d, prefix):
    matches = []
    for o in d.rootComponent.allOccurrences:
        if o.component.name.rstrip('_') == prefix.rstrip('_'):
            for body in o.bRepBodies:
                if body.isSolid:
                    matches.append((o, body))
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one solid for {prefix}, found {len(matches)}. Re-link the original PSU.')
    return matches[0]


def volume(body):
    return body.physicalProperties.volume


def inventory(d):
    rows = inspect_design(d)['rows']
    groups = {}
    for row in rows:
        if not any(b.get('solid') for b in row['bodies']):
            continue
        key = row['part_number']
        if key not in groups:
            groups[key] = {'part_number':key,'name':row['component'],'quantity':0}
        groups[key]['quantity'] += 1
    return list(groups.values())


def prepare(d):
    for o in d.rootComponent.allOccurrences:
        o.isLightBulbOn = True
        for sketch in o.component.sketches:
            sketch.isVisible = False
        for b in o.bRepBodies:
            try:
                b.isLightBulbOn = b.isSolid
            except Exception:
                pass
    for c in [d.rootComponent]+list(components(d)):
        for b in c.bRepBodies:b.isLightBulbOn=b.isSolid
        for s in c.sketches:s.isVisible=False
        for collection in [c.constructionAxes,c.constructionPlanes,c.constructionPoints]:
            for item in collection:item.isLightBulbOn=False
    import staged_ops
    if staged_ops.enabled(d):
        staged_ops.visibility(d,staged_ops.current(d))
    camera = adsk.core.Application.get().activeViewport.camera
    camera.eye = adsk.core.Point3D.create(70,55,60)
    camera.target = adsk.core.Point3D.create(0,2,0)
    camera.upVector = adsk.core.Vector3D.create(0,1,0)
    camera.isFitView = True
    camera.isSmoothTransition = False
    adsk.core.Application.get().activeViewport.camera = camera
    __import__("adsk").doEvents()
    capture(d)
    import preview_mesh
    __import__('importlib').reload(preview_mesh)
    preview_mesh.export(d)


def capture(d):
    # Viewport export is the actual Fusion model, not substitute geometry.
    path = ROOT / ('preview-' + d.parentDocument.creationId + '.png')
    app = adsk.core.Application.get()
    app.activeViewport.refresh()
    if app.activeViewport.saveAsImageFile(str(path), 1200, 540):
        d.rootComponent.attributes.add(GROUP, 'preview', str(path))
        d.rootComponent.attributes.add(GROUP, 'preview_revision', str(__import__('time').time()))


def focus_latch(d):
    """Frame the actual service bore after approval so it can be inspected."""
    occurrence=next((o for o in d.rootComponent.allOccurrences if o.component.name.startswith('FB_V3_PSU_LATCH_')),None)
    if not occurrence:return
    box=occurrence.boundingBox
    target=adsk.core.Point3D.create((box.minPoint.x+box.maxPoint.x)/2,(box.minPoint.y+box.maxPoint.y)/2,(box.minPoint.z+box.maxPoint.z)/2)
    viewport=adsk.core.Application.get().activeViewport;camera=viewport.camera
    camera.cameraType=adsk.core.CameraTypes.OrthographicCameraType
    camera.target=target;camera.eye=adsk.core.Point3D.create(target.x-15,target.y+6,target.z+5)
    camera.upVector=adsk.core.Vector3D.create(0,1,0);camera.isFitView=False
    camera.setExtents(12,8);camera.isSmoothTransition=True;viewport.camera=camera
    __import__('adsk').doEvents();capture(d)


def export_step(d, baseline=False):
    config = json.loads((ROOT/'config.json').read_text())
    folder = Path(config['project'])/'exports'/d.parentDocument.creationId
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ('PSU-original-baseline.step' if baseline else 'PSU-fabiq-reviewed.step')
    if baseline and path.exists():
        return str(path)
    options = d.exportManager.createSTEPExportOptions(str(path))
    visibility=[(o,o.isLightBulbOn) for o in d.rootComponent.allOccurrences]
    try:
        for o,_ in visibility:o.isLightBulbOn=True
        if not d.exportManager.execute(options) or not path.exists() or path.stat().st_size < 100:
            raise RuntimeError('Fusion STEP export failed')
    finally:
        for o,visible in visibility:o.isLightBulbOn=visible
    if not baseline:
        d.rootComponent.attributes.add(GROUP, 'export_path', str(path))
    return str(path)


def solid_native(proxy):
    return proxy.nativeObject if proxy.nativeObject else proxy


def cut_pattern(d, action):
    prefix = 'FB_V3_PSU_COVER_' if action == 'vent' else 'FB_V3_PSU_LATCH_'
    occurrence, proxy = mapped_body(d, prefix)
    body = solid_native(proxy)
    component = body.parentComponent
    planes = [f for f in body.faces if f.geometry.surfaceType == adsk.core.SurfaceTypes.PlaneSurfaceType]
    face = max(planes, key=lambda f:f.area)
    sketch = component.sketches.add(face)
    sketch.name = 'fabiq ' + ('standard vent pattern' if action == 'vent' else 'latch access hole')
    sketch.attributes.add(GROUP, 'operation', action)
    before = volume(proxy)
    try:
        bb = face.boundingBox
        points = [sketch.modelToSketchSpace(adsk.core.Point3D.create(x,y,z))
            for x in (bb.minPoint.x,bb.maxPoint.x)
            for y in (bb.minPoint.y,bb.maxPoint.y)
            for z in (bb.minPoint.z,bb.maxPoint.z)]
        xmin,xmax = min(p.x for p in points),max(p.x for p in points)
        ymin,ymax = min(p.y for p in points),max(p.y for p in points)
        cx,cy = (xmin+xmax)/2,(ymin+ymax)/2
        if action == 'vent':
            long_x = xmax-xmin > ymax-ymin
            short = min(xmax-xmin,ymax-ymin)
            long = max(xmax-xmin,ymax-ymin)
            count = 12
            pitch = long*0.66/(count-1)
            width,thickness = short*0.82,min(1.6,pitch*0.55)
            if short < 2 or long < 10:
                raise ValueError('Cover face dimensions do not match the mapped PSU')
            for i in range(count):
                delta = (i-(count-1)/2)*pitch
                x,y = (cx+delta,cy) if long_x else (cx,cy+delta)
                dx,dy = (thickness/2,width/2) if long_x else (width/2,thickness/2)
                sketch.sketchCurves.sketchLines.addTwoPointRectangle(
                    adsk.core.Point3D.create(x-dx,y-dy,0),adsk.core.Point3D.create(x+dx,y+dy,0))
            expected_area = width*thickness
            profiles = [p for p in sketch.profiles if abs(p.areaProperties().area-expected_area)<expected_area*0.02]
            if len(profiles) != count:
                raise ValueError(f'Expected {count} enclosed vent profiles, found {len(profiles)}')
        else:
            # Largest planar latch face; 4 mm standardized access bore.
            p = sketch.modelToSketchSpace(face.pointOnFace)
            # Use the face's geometric middle when possible, not its edge sample.
            sketch.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cx,cy,0),0.2)
            expected_area = __import__('math').pi*0.2**2
            profiles = [p for p in sketch.profiles if abs(p.areaProperties().area-expected_area)<expected_area*0.02]
            if len(profiles) != 1:
                raise ValueError('The mapped latch hole intersects an existing edge. No change applied.')
        collection = adsk.core.ObjectCollection.create()
        for profile in profiles:
            collection.add(profile)
        extrudes = component.features.extrudeFeatures
        inp = extrudes.createInput(collection, adsk.fusion.FeatureOperations.CutFeatureOperation)
        inp.participantBodies = [body]
        inp.setSymmetricExtent(adsk.core.ValueInput.createByString('10 mm'), True)
        feature = extrudes.add(inp)
        feature.name = 'fabiq - ' + action
        feature.attributes.add(GROUP, 'operation', action)
        sketch.isVisible = False
        d.computeAll()
        after = volume(mapped_body(d,prefix)[1])
        if not (0 < after < before-0.00001):
            feature.deleteMe()
            raise RuntimeError('Solid-volume check failed; the geometry change was rolled back.')
        component.attributes.add(GROUP, 'original_part_number', component.partNumber)
        component.partNumber = 'FAB-PSU-CVR-V12' if action == 'vent' else 'FAB-PSU-LATCH-D4'
        return {'component':prefix,'before_cm3':before,'after_cm3':after,'removed_cm3':before-after,'feature':feature.name}
    except Exception:
        if sketch.isValid:
            sketch.deleteMe()
        raise


def undo_action(d, action):
    if action == 'fan':
        attr=d.rootComponent.attributes.itemByName(GROUP,'fan_plan')
        if attr: attr.deleteMe()
        return
    features = []
    sketches = []
    for c in components(d):
        for f in c.features.extrudeFeatures:
            tag = f.attributes.itemByName(GROUP,'operation')
            if tag and tag.value == action:
                features.append(f)
        for s in c.sketches:
            tag = s.attributes.itemByName(GROUP,'operation')
            if tag and tag.value == action:
                sketches.append(s)
    for f in sorted(features,key=lambda f:f.timelineObject.index,reverse=True):
        f.deleteMe()
    for s in sketches:
        if s.isValid:
            s.deleteMe()
    prefix = 'FB_V3_PSU_COVER_' if action == 'vent' else 'FB_V3_PSU_LATCH_'
    for c in components(d):
        if c.name.rstrip('_') == prefix.rstrip('_') or action == 'source' and 'M3X9' in c.name.upper():
            old = c.attributes.itemByName(GROUP,'original_part_number')
            if old:
                c.partNumber = old.value
                old.deleteMe()
            supplier = c.attributes.itemByName(GROUP,'supplier')
            if supplier:
                supplier.deleteMe()


def apply_psu(d, action):
    root = d.rootComponent
    attr = root.attributes.itemByName(GROUP,'applied')
    done = json.loads(attr.value) if attr else []
    if action == 'focus':
        prepare(d)
        return 'Showing the linked PSU in Fusion.'
    if action == 'export':
        return 'Exported reviewed STEP: ' + export_step(d)
    if action in ('reset','undo'):
        if action == 'undo' and not done:
            return 'There are no approvals to undo in this document.'
        removed = list(reversed(done)) if action == 'reset' else [done[-1]]
        remaining = [] if action == 'reset' else done[:-1]
        for a in removed:
            undo_action(d,a)
        root.attributes.add(GROUP,'applied',json.dumps(remaining))
        for a in removed:
            record = root.attributes.itemByName(GROUP,'verification_'+a)
            if record:
                record.deleteMe()
        d.computeAll()
        export_step(d)
        (ROOT/'psu-inspection.json').write_text(json.dumps(inspect_design(d)))
        (ROOT/'psu-bom.json').write_text(json.dumps({'document_id':d.parentDocument.creationId,'rows':inventory(d),'applied':remaining}))
        prepare(d)
        return ('Change undone. Geometry, BOM and STEP restored.' if action == 'undo'
                else 'Starting state restored. All four opportunities are ready for review.')
    if action not in ('vent','latch','source','fan'):
        raise ValueError('Unsupported PSU operation')
    if action in done:
        return 'This opportunity has already been applied to the linked PSU.'
    export_step(d,baseline=True)
    record = None
    try:
        if action in ('vent','latch'):
            record = cut_pattern(d,action)
        elif action == 'source':
            screws = [c for c in components(d) if 'M3X9' in c.name.upper()]
            if not screws:
                raise ValueError('No M3x9 fasteners found in the linked PSU')
            for c in screws:
                c.attributes.add(GROUP,'original_part_number',c.partNumber)
                c.attributes.add(GROUP,'supplier','Portfolio contract / M-4010')
                c.partNumber = 'FST-M3-9-CONTRACT'
        output = export_step(d)
    except Exception:
        undo_action(d,action)
        d.computeAll()
        raise
    done.append(action)
    root.attributes.add(GROUP,'applied',json.dumps(done))
    if record:
        root.attributes.add(GROUP,'verification_'+action,json.dumps(record))
        audit_path = Path(output).parent / ('verification-'+action+'.json')
        audit_path.write_text(json.dumps({'document_id':d.parentDocument.creationId,'operation':action,'geometry':record,'export_path':output},indent=2))
    (ROOT/'psu-inspection.json').write_text(json.dumps(inspect_design(d)))
    (ROOT/'psu-bom.json').write_text(json.dumps({'document_id':d.parentDocument.creationId,'rows':inventory(d),'applied':done,'export_path':output}))
    prepare(d)
    if action == 'latch':focus_latch(d)
    return {'vent':'Cut a 12-slot ventilation grille across the real PSU cover.',
            'latch':'Cut a 4 mm access hole into the real PSU latch.',
            'source':'Updated both M3x9 fasteners in the PSU BOM.',
            'fan':'Approved the fan sourcing plan. Geometry is unchanged.'}[action] + ' Reviewed STEP exported.'
