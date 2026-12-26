"""Check desktop readback routing, optional deployment and immutable requests."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/d) for d in ('Resources','windows','studio')]
import hk_readback as hk
import desktop_state
import native_setup
import model_catalog


class Readback(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=ROOT/'temp')
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def test_deployment(self):
        for platform, variant in [('darwin','hk-asr-mlx8'),('win32','hk-asr-native')]:
            settings = desktop_state.defaults('zh-HK')
            self.assertEqual(hk.deployment({},settings,platform),dict(hkReadback=variant))
            for value in [dict(hkReadback=False),dict(dubLanguages=['zh','en'])]:
                self.assertEqual(hk.deployment({},dict(settings,**value),platform),{})
        hardware=dict(platform='windows',architecture='x86_64',backend='cpu',memoryGB=24,acceleratorMemoryGB=0,acceleratorFreeMemoryGB=0)
        with patch.object(native_setup,'data_root',return_value=self.root):
            plain=native_setup.plan(hardware=hardware)
            p=native_setup.plan(hardware=hardware,requested={'hkReadback':'hk-asr-native'})
        self.assertEqual(p['roles']['asr'],plain['roles']['asr'])
        self.assertEqual(p['engine'],'ming3')
        self.assertEqual(p['roles']['hkReadback'],'hk-asr-native')
        self.assertEqual(p['modelDownloadBytes']-plain['modelDownloadBytes'],next(r['bytes'] for r in p['downloads'] if r['id']=='hk-asr-native'))

    def test_saved_request(self):
        for mode in ('basic','expert'):
            root=self.root/mode
            store=desktop_state.Store(root)
            store.mode=mode
            store.settings.update(dubLanguages=['zh','yue'],ttsBackend='ming3',selectedEngines=['ming3'])
            video=root/'test.mp4';video.parent.mkdir(parents=True,exist_ok=True);video.write_bytes(b'fixture')
            row=dict(id='test',status='pending',video=str(video))
            path=store.submit(row);data=path.read_bytes()
            self.assertEqual(json.loads(data)['hkReadbackRevision'],hk.REVISION)
            store.settings.update(hkReadback=False)
            row.update(status='paused')
            self.assertEqual(store.submit(row).read_bytes(),data)

    def test_unconfirmed_and_resume(self):
        cfg=dict(storage=str(self.root),dubLanguages=['yue'],targetLanguage='yue')
        hk.freeze(cfg)
        path=self.root/'take.wav';path.write_bytes(bytes(256))
        take=dict(index=1,text='今日去邊度',renderedAudio=str(path),renderedSeconds=1)
        rows=[take,dict(take,originalPreserved=True),dict(take,skipped=True)]
        def listen(cfg,job,items,cache,seconds):
            self.assertEqual(len(items),1)
            self.assertEqual(set(items[0]),{'key','audio'})
            cache.write_text(json.dumps({items[0]['key']:dict(heard='完全唔同')}))
            return 'complete'
        with patch.object(model_catalog,'resolve'),patch.object(hk,'_listen',side_effect=listen) as spy:
            for lang in ('zh','en'):
                hk.review(dict(cfg,targetLanguage=lang),self.root,rows,[],print)
            spy.assert_not_called()
            for _ in range(2):
                warnings=[]
                hk.review(cfg,self.root,rows,warnings,print)
                self.assertEqual([w['index'] for w in warnings],[1])
            path.write_bytes(bytes(512))
            warnings=[];hk.review(cfg,self.root,rows,warnings,print)
            self.assertEqual(take['hkReadback']['result'],'undecided')
            self.assertFalse(warnings)
            spy.assert_called_once()
        self.assertEqual(hk.compare('今天天氣好',''),'undecided')
        self.assertEqual(hk.compare('真係好呀','真係好啊'),'similar')


if __name__=='__main__':unittest.main()
