"""Document-bound Fusion bridge. All Fusion reads/writes run on the main thread."""
import json
import sys
import threading
import time
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib
import protocol
importlib.reload(protocol)
from protocol import ROOT, validate, write_json, require_link

EVENT = 'Fabiq.DocumentBridge.v2'
GROUP = 'FabiqPSU'
app = None
handlers = []
worker = None
stop_event = threading.Event()
linked_id = None
catalog_cache = {}


def design_for(doc):
    return adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))


def documents():
    return [(doc.creationId, doc, design_for(doc)) for doc in app.documents if design_for(doc)]


def resolve(ident):
    matches = [(doc, d) for key, doc, d in documents() if key == ident]
    if len(matches) != 1:
        raise ValueError('This Fusion document is closed or ambiguous. Select an open document again.')
    return matches[0]


def supported(d):
    names = [o.component.name.upper() for o in d.rootComponent.allOccurrences]
    return any('FB_V3_PSU_BASE_' in n for n in names) and any('FB_V3_PSU_COVER_' in n for n in names)


def applied(d):
    value = d.rootComponent.attributes.itemByName(GROUP, 'applied')
    return json.loads(value.value) if value else []


def doc_info(doc, d):
    project = 'Local document'
    try:
        if doc.dataFile:
            project = doc.dataFile.parentProject.name
    except Exception:
        pass
    root = d.rootComponent
    extra = {}
    for key in ['preview','preview_revision','export_path','fan_plan','stage','exploded','staged_mode','preview_annotations','collapse_verified']:
        a = root.attributes.itemByName(GROUP,key)
        extra[key] = a.value if a else None
    return {**extra, 'id':doc.creationId, 'name':doc.name, 'project':project,
            'active':doc.isActive, 'supported':supported(d),
            'applied':applied(d), 'occurrences':d.rootComponent.allOccurrences.count}


def publish():
    docs = [doc_info(doc, d) for _, doc, d in documents()]
    active = next((v['id'] for v in docs if v['active']), None)
    write_json(ROOT / 'fusion-state.json', {'version':2, 'time':time.time(),
        'active_id':active, 'linked_id':linked_id, 'documents':docs})


def inspect_design(d):
    import psu_ops
    importlib.reload(psu_ops)
    return psu_ops.inspect_design(d)


def target(command):
    ident = require_link(command, linked_id)
    doc, d = resolve(ident)
    if not supported(d):
        raise ValueError('Select the imported OCP PSU document. This file has no mapped PSU components.')
    doc.activate()
    return doc, d


def execute(command):
    global linked_id
    action = command['action']
    if action == 'inspect':
        doc, d = resolve(command.get('document_id') or app.activeDocument.creationId)
        write_json(ROOT / 'psu-inspection.json', inspect_design(d))
        return 'Read the active CAD assembly and its solid geometry.'
    if action == 'link':
        doc, d = resolve(command.get('document_id'))
        if not supported(d):
            raise ValueError('This document has no mapped OCP PSU components. Choose the PSU STEP document.')
        if doc.name.startswith('Untitled'):
            doc.name = 'OCP ORv3 — 3 kW PSU'
        linked_id = doc.creationId
        doc.activate()
        import psu_ops
        importlib.reload(psu_ops)
        psu_ops.prepare(d)
        write_json(ROOT / 'psu-inspection.json', inspect_design(d))
        write_json(ROOT / 'psu-bom.json', {'document_id':doc.creationId,'rows':psu_ops.inventory(d),'applied':applied(d)})
        return 'Linked to ' + doc.name
    if action == 'activate':
        doc, _ = resolve(command.get('document_id'))
        doc.activate()
        return 'Activated ' + doc.name
    if action == 'import_psu':
        config = json.loads((ROOT / 'config.json').read_text())
        path = Path(config['psu_step'])
        doc = app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(path)))
        if not doc:
            raise RuntimeError('Fusion could not import the PSU STEP')
        doc.name = 'OCP ORv3 — 3 kW PSU'
        execute({'action':'link','document_id':doc.creationId})
        return 'Opened and linked the original OCP PSU STEP assembly.'
    doc, d = target(command)
    if action == 'fan':
        plan = command.get('fan_plan', {})
        tariff = float(plan.get('tariff',25))
        if not 0 <= tariff <= 60 or not isinstance(plan.get('air'),bool):
            raise ValueError('Choose a tariff between 0 and 60 percent and a freight option.')
        freight = 5.8 if plan['air'] else 1.2
        landed = (16+16*tariff/100+freight)*1.06
        plan.update({'tariff':tariff,'landed':landed,'saving':28-landed})
        d.rootComponent.attributes.add(GROUP,'fan_plan',json.dumps(plan))
    import staged_ops
    importlib.reload(staged_ops)
    if action == 'stage':
        return staged_ops.show_stage(d, command.get('stage'))
    if action == 'explode':
        if not isinstance(command.get('explode'),bool):
            raise ValueError('Choose Explode or Collapse.')
        return staged_ops.explode(d,command['explode'])
    if action == 'staged_mode':
        if not isinstance(command.get('staged_mode'),bool):
            raise ValueError('Choose a staged mode.')
        staged_ops.collapse(d)
        staged_ops.put(d,'staged_mode',command['staged_mode'])
        import psu_ops
        psu_ops.prepare(d)
        return 'Staged build enabled.' if command['staged_mode'] else 'Legacy review enabled.'
    if action in ('vent','latch','source','fan') and staged_ops.enabled(d):
        from stage_rules import unlocked
        if action not in unlocked(staged_ops.current(d)):
            raise ValueError('Add this component with Next stage before approving it.')
    if action in ('vent','latch','source','fan','undo','reset','export'):
        staged_ops.collapse(d)
    message = apply_psu(d, action)
    if action == 'reset' and staged_ops.enabled(d):
        staged_ops.show_stage(d,1)
    return message


def apply_psu(d, action):
    import psu_ops
    importlib.reload(psu_ops)
    return psu_ops.apply_psu(d, action)


class MainThreadHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        try:
            command = json.loads(args.additionalInfo)
            if command.get('action') == 'refresh':
                publish()
                return
            ident, _ = validate(command)
            result_path = ROOT / f'result-{ident}.json'
            if result_path.exists():
                return
            try:
                if command['action'] not in ('inspect','link') and app.userInterface.activeCommand != 'SelectCommand':
                    raise ValueError('Finish the current Fusion command, then retry.')
                message = execute(command)
                publish()
                write_json(result_path, {'id':ident, 'ok':True, 'message':message})
            except Exception as error:
                write_json(result_path, {'id':ident, 'ok':False, 'message':str(error)})
                (ROOT / 'last-error.txt').write_text(traceback.format_exc())
        except Exception:
            (ROOT / 'last-error.txt').write_text(traceback.format_exc())


def poll():
    path = ROOT / 'command.json'
    try:
        seen = json.loads(path.read_text()).get('id')
    except Exception:
        seen = None
    tick = 0
    while not stop_event.wait(0.5):
        write_json(ROOT / 'heartbeat.json', {'time':time.time(), 'version':2})
        try:
            command = json.loads(path.read_text())
            ident, _ = validate(command)
            if ident != seen:
                seen = ident
                app.fireCustomEvent(EVENT, json.dumps(command))
        except (OSError, ValueError):
            pass
        tick += 1
        if tick % 4 == 0:
            app.fireCustomEvent(EVENT, json.dumps({'action':'refresh'}))


def run(context):
    global app, worker, linked_id
    app = adsk.core.Application.get()
    ROOT.mkdir(parents=True, exist_ok=True)
    stop_event.clear()
    event = app.registerCustomEvent(EVENT)
    handler = MainThreadHandler()
    event.add(handler)
    handlers.append(handler)
    publish()
    worker = threading.Thread(target=poll, daemon=True)
    worker.start()


def stop(context):
    stop_event.set()
    if worker:
        worker.join(timeout=2)
    if app:
        app.unregisterCustomEvent(EVENT)
    handlers.clear()
    (ROOT / 'heartbeat.json').unlink(missing_ok=True)
