"""Exercise the production catalogue, the Windows planner and frozen jobs."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'Resources'), str(ROOT/'windows'), str(ROOT/'studio')]
from backend import Studio
from use_terms import document
import model_maintenance
import desktop_state
import ming3
import ming_native
import native_setup
import shared_backend


class MingProduction(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(dir=ROOT/'temp')
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)

    def plan(self, ram, gpu=0, **kwargs):
        h = dict(platform='windows',architecture='x86_64',backend='cuda' if gpu else 'cpu',
                 memoryGB=ram,acceleratorMemoryGB=gpu,acceleratorFreeMemoryGB=gpu)
        with patch.object(native_setup, 'data_root', return_value=self.root):
            return native_setup.plan(hardware=h, **kwargs)

    def test_automatic_memory_choice(self):
        for gpu in (0, 4, 12):
            p = self.plan(24, gpu)
            self.assertEqual((p['engine'], p['voiceBackend'], p['roles']['voice']), ('ming3','cpu',ming_native.MODEL))
            self.assertTrue(p['canDeployModels'])
            self.assertIn(p['recommendedPreset'], ('ming','ming-cpu'))
            self.assertEqual(self.plan(32, gpu)['engine'], 'drama3')
        self.assertNotEqual(self.plan(12)['engine'],'ming3')
        small = self.plan(16)
        self.assertEqual(small['engine'],'ming3')
        self.assertIn('no-compatible-text-model',small['blockers'])
        self.assertFalse(small['canDeployModels'])
        for gpu in (4,12):
            p = self.plan(16,gpu)
            self.assertIsNone(p['recommendedPreset'])

    def test_manual_choices_survive(self):
        self.assertEqual(self.plan(24,engine='gpt-sovits-v2')['engine'],'gpt-sovits-v2')
        self.assertEqual(self.plan(64,engine='ming3')['roles']['voice'],ming_native.MODEL)
        self.assertEqual(self.plan(24,requested={'voice':'drama3-native-q2'})['engine'],'drama3')

    def test_optional_voice_download_keeps_cosy_and_paused_work(self):
        for platform, ident in [('darwin', ming3.MODEL), ('win32', ming_native.MODEL)]:
            with self.subTest(platform=platform):
                root = self.root/platform
                root.mkdir()
                studio = Studio(root, ROOT/'Resources', platform=platform)
                studio.dispatch('accept-use-terms', dict(accepted=True, sha256=document()['sha256'], language='en'))
                studio.store.settings.update(ttsBackend='cosyvoice3', defaultAudioEngine='cosyvoice3',
                                             selectedEngines=['cosyvoice3'])
                studio.store.queue = [dict(id='fixture', status='paused', video='unused.mp4')]
                studio.store.save()
                saved = studio.store.path.read_bytes()
                selection = root/'model-selections.json'
                original = json.dumps(dict(voice='cosy-native-0.5b', cosyvoice3='cosy-native-0.5b'))
                selection.write_text(original)
                choices = studio.dispatch('model-choices', {})
                self.assertEqual([r['id'] for r in choices if r['engine']=='ming3'], [ident])
                row, folder = model_maintenance.model(root, ident, platform)
                self.assertTrue(all(f.get('sha') and f['size'] > 0 for f in row['files']))
                self.assertEqual(studio.dispatch('maintain-model', dict(id=ident))['modelID'], ident)
                batch = studio.dispatch('maintain-models', dict(ids=[ident]))
                self.assertEqual(batch['modelIDs'], [ident])
                self.assertFalse(folder.exists())
                # Use tiny local bytes for maintenance. No live network or model runtime is required.
                content = b'optional voice'
                item = dict(path='fixture.bin', size=len(content), sha=hashlib.sha256(content).hexdigest())
                fixture = dict(row, files=[item], bytes=len(content))
                def transfer(url, path, sha, size):
                    self.assertIn(row['revision'], url)
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
                with patch.object(model_maintenance, 'model', return_value=(fixture, folder)), \
                     patch('model_download.download', side_effect=transfer) as download, \
                     contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(model_maintenance.maintain_many(root, [ident], platform), [])
                    check = model_maintenance.maintain(root, ident, platform=platform)
                    download.assert_called_once()
                    self.assertEqual(check['reused'], 1)
                self.assertEqual(selection.read_text(), original)
                self.assertEqual(studio.store.path.read_bytes(), saved)
                self.assertNotIn(ident, studio.selected_model_ids())

    def test_freeze_and_resume(self):
        store = desktop_state.Store(self.root)
        video = self.root/'input.mp4'
        video.write_bytes(b'isolated settings fixture')
        row = dict(id='clip',video=str(video),status='pending')
        store.settings.update(selectedEngines=['ming3'],ttsBackend='ming3',defaultAudioEngine='ming3')
        request = store.submit(row)
        cfg = json.loads(request.read_text())
        self.assertEqual(cfg['mingRevision'],ming3.REVISION)
        self.assertEqual(cfg['mingModel'],ming3.MODEL)
        self.assertEqual(cfg['ttsBackend'],'ming3')
        store.settings.update(selectedEngines=['drama3'],ttsBackend='drama3')
        row.update(status='paused')
        self.assertEqual(Path(store.submit(row)),request)
        self.assertEqual(json.loads(request.read_text()),cfg)

    def test_windows_requires_exact_receipt(self):
        worker=self.root/'runtimes/worker'/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
        worker.parent.mkdir(parents=True)
        worker.touch()
        cfg=dict(storage=str(self.root),mingRevision=ming_native.REVISION)
        marker=self.root/'ming3-windows-ready.json'
        good=dict(modelLoadPassed=True,speechInferencePassed=True,backend='cpu',
                  variant=ming_native.MODEL, revision=ming_native.REVISION)
        for change in [dict(speechInferencePassed=False),dict(revision='old'),dict(variant='unverified')]:
            marker.write_text(json.dumps(dict(good,**change)))
            with self.assertRaises(ValueError):
                shared_backend.launch_spec(cfg,'ming3',{})
        marker.write_text(json.dumps(good))
        _, job=shared_backend.launch_spec(cfg,'ming3',dict(device='cuda'))
        self.assertEqual(job['device'],'cpu')
        self.assertEqual(job['mingModel'],ming_native.MODEL)
        with self.assertRaises(ValueError):
            shared_backend.launch_spec(cfg,'ming3',dict(mingRevision='old'))
