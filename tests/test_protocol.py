import importlib.util
from pathlib import Path
import tempfile
import unittest
import uuid

MODULE = Path(__file__).resolve().parents[1]/'fusion/ThreadlineBridge/protocol.py'
spec = importlib.util.spec_from_file_location('protocol', MODULE)
protocol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(protocol)

class ProtocolTests(unittest.TestCase):
 def test_generated_python_cannot_be_executed(self):
  with self.assertRaises(ValueError):
   protocol.validate({'id':str(uuid.uuid4()),'action':"exec(open('/etc/passwd').read())"})
 def test_result_filename_cannot_escape_bridge_directory(self):
  for value in ['../result', 123, 'a'*36+'../../../', None]:
   with self.assertRaises(ValueError):
    protocol.validate({'id':value,'action':'vent'})
 def test_accepts_supported_edit(self):
  ident = str(uuid.uuid4())
  self.assertEqual(protocol.validate({'id':ident,'action':'vent'}),(ident,'vent'))
 def test_undo_requires_the_same_document_binding(self):
  ident = str(uuid.uuid4())
  command = {'id':ident,'action':'undo','document_id':'psu-a'}
  self.assertEqual(protocol.validate(command),(ident,'undo'))
  self.assertEqual(protocol.require_link(command,'psu-a'),'psu-a')
  with self.assertRaises(ValueError):
   protocol.require_link(command,'psu-b')
 def test_wrong_document_is_rejected(self):
  with self.assertRaises(ValueError):
   protocol.require_link({'document_id':'other-open-document'},'linked-psu')
 def test_missing_link_is_rejected(self):
  with self.assertRaises(ValueError):
   protocol.require_link({},None)
 def test_exact_link_is_preserved(self):
  self.assertEqual(protocol.require_link({'document_id':'linked-psu'},'linked-psu'),'linked-psu')
 def test_atomic_result_is_complete_json(self):
  import json
  with tempfile.TemporaryDirectory() as temp:
   path = Path(temp)/'result.json'
   protocol.write_json(path,{'ok':False,'message':'Finish the current Fusion command'})
   self.assertFalse(json.loads(path.read_text())['ok'])
   self.assertFalse(path.with_suffix('.tmp').exists())

if __name__ == '__main__': unittest.main()
