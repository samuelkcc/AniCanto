"""Actual shared planner; no download, user-data writes or inference claims."""
import json,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'Resources'),str(ROOT/'windows')]
import native_setup,voice_models,studio_core
class WindowsLocalDeploymentTests(unittest.TestCase):
 def test_ollama_upgrade_keeps_model_data_and_replaces_old_tool_files(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);target=root/'tools/ollama';target.mkdir(parents=True)
   (target/'old.dll').write_bytes(b'old')
   (target/'ollama.exe').write_bytes(b'old')
   model=root/'models/ollama';model.mkdir(parents=True)
   (model/'existing-weight').write_bytes(b'model')
   def fixture_download(url,destination,digest,size):
    destination.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(destination,'w') as archive:archive.writestr('ollama.exe',b'new')
   with patch.object(native_setup,'data_root',return_value=root),patch.object(native_setup,'download',side_effect=fixture_download) as download:
    self.assertEqual(native_setup.tool('ollama'),target)
    self.assertEqual(native_setup.tool('ollama'),target)
    self.assertEqual(download.call_count,1)
   self.assertEqual((target/'ollama.exe').read_bytes(),b'new')
   self.assertFalse((target/'old.dll').exists())
   self.assertEqual((model/'existing-weight').read_bytes(),b'model')
 def test_qwen4_uses_its_own_manifest_and_checks_runtime_version(self):
  from native_service import minimum_for_models,service
  from native_vision import model_id
  row=next(r for r in native_setup.catalog() if r['id']=='qwen4:35b-a3b-q4_K_M')
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);manifest=next(f for f in row['files'] if f.get('content'))
   source=native_setup.folder(root,row)/manifest['path'];source.parent.mkdir(parents=True)
   source.write_text(manifest['content'],encoding='utf-8')
   alias=native_setup.pin_ollama_manifest(root,row)
   self.assertEqual(alias,row['id']+'-canto-'+row['manifestSHA256'][:12])
   self.assertEqual(source.with_name(alias.split(':',1)[1]).read_bytes(),source.read_bytes())
   self.assertEqual(model_id({'model':alias}),(alias,alias))
   self.assertEqual(minimum_for_models('qwen3.5:35b',alias),'0.40.21')
   self.assertIsNone(minimum_for_models('qwen3.5:35b'))
   binary=root/'tools/ollama/ollama.exe';binary.parent.mkdir(parents=True);binary.touch()
   for version,accepted in [('0.40.6',False),('0.40.21-rc1',False),('0.40.21',True),('v0.41.0',True)]:
    with self.subTest(version=version),patch('native_service.request',side_effect=[OSError(),{'version':version}]),patch('native_service.subprocess.Popen') as spawn:
     spawn.return_value.poll.return_value=None
     if accepted:
      with service(root,minimum_version='0.40.21'):pass
     else:
      with self.assertRaisesRegex(ValueError,'requires Ollama 0.40.21'):
       with service(root,minimum_version='0.40.21'):pass
     spawn.return_value.terminate.assert_called_once()
 def test_qwen4_plan_can_use_host_memory_and_keeps_the_existing_default(self):
  rows=native_setup.catalog();ident='qwen4:35b-a3b-q4_K_M'
  hardware=dict(platform='windows',architecture='x86_64',nativeWorkflowVersion=1,backend='cuda',memoryGB=64,acceleratorMemoryGB=24)
  def plan(requested,hardware):
   return studio_core.call('deployment',hardware=hardware,models=rows,engine='gpt-sovits-v2',requestedModels=requested)
  self.assertEqual(plan({},hardware)['roles']['text'],'qwen3.5:9b')
  self.assertEqual(plan({'text':ident},hardware)['roles']['text'],ident)
  with self.assertRaisesRegex(ValueError,'incompatible-requested-model'):
   plan({'text':ident},dict(hardware,memoryGB=32))
 def test_each_retained_official_voice_can_be_planned_and_resolves_same_folder(self):
  rows=native_setup.catalog();hardware=dict(platform='windows',architecture='x86_64',nativeWorkflowVersion=1,backend='cuda',memoryGB=64,acceleratorMemoryGB=24)
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for engine,variants in [('voxcpm2',['voxcpm2-2b-bf16']),('wsyue',['wsyue-cosy2-zjg'])]:
    for ident in variants:
     with self.subTest(ident=ident):
      plan=studio_core.call('deployment',hardware=hardware,models=rows,engine=engine,installedModels=[],selectedModels={},requestedModels={'voice':ident},singleModelPerCategory=True)
      self.assertEqual(plan['blockers'],[]);self.assertEqual(plan['engine'],engine);self.assertEqual(plan['roles']['voice'],ident)
      row=next(r for r in rows if r['id']==ident)
      self.assertEqual(row['nativeFormat'],'pytorch')
      self.assertEqual(native_setup.folder(root,row),voice_models.folder(root,voice_models.choice(engine,ident)))
 def test_one_engine_probe_does_not_certify_another_engine(self):
  from native_models import missing_setup
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);marker=root/'local-windows-ready.json'
   state=dict(modelLoadPassed=True,speechInferencePassed=True,engines=['voxcpm2','wsyue'],verifiedEngines=['wsyue'])
   marker.write_text(json.dumps(state))
   self.assertEqual(missing_setup(root,['wsyue']),[])
   self.assertEqual(missing_setup(root,['voxcpm2','wsyue']),['voxcpm2'])
 def test_other_native_engines_are_not_removed(self):
  active={x['id'] for x in studio_core.catalog()['engines']}
  self.assertTrue({'drama3','cosyvoice3','voxcpm2','wsyue'}.issubset(active))
if __name__=='__main__':unittest.main()
