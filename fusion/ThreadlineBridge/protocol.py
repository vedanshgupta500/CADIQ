"""Small, auditable command contract. No generated Python is executed."""
import json
import os
from pathlib import Path

ROOT = Path.home() / 'Library/Application Support/Threadline'
ACTIONS = {'link', 'inspect', 'activate', 'import_psu', 'vent', 'latch', 'source', 'fan', 'reset', 'undo', 'stage', 'explode', 'staged_mode', 'export', 'focus'}

def validate(command):
    if not isinstance(command, dict):
        raise ValueError('Command must be an object')
    ident = command.get('id', '')
    if not isinstance(ident, str) or len(ident) != 36 or any(c not in '0123456789abcdef-' for c in ident.lower()):
        raise ValueError('Invalid request ID')
    if command.get('action') not in ACTIONS:
        raise ValueError('Unsupported operation')
    return ident, command['action']

def write_json(path, value):
    path = Path(path)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value))
    os.replace(temp, path)


def require_link(command, linked_id):
    ident = command.get('document_id')
    if not isinstance(ident, str) or not ident or ident != linked_id:
        raise ValueError('The linked Fusion document changed. Select and link the PSU again.')
    return ident
