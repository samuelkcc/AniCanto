"""Desktop identity, playback and finite listening tests. Use only local fixtures."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Resources'))
import desktop_voice_guard as guard
import mix_balance
import speechcheck
import track_control


def entry(i,x,y,clean=True,actor=None):
    v=np.array([x,y],dtype=float)
    v/=np.linalg.norm(v)
    return dict(i=i,vector=v,rank=100-i,parts=[v,v],clean=clean,missing=not clean,actor=actor)


class VoiceTests(unittest.TestCase):
    def test_frozen_request_only(self):
        self.assertFalse(guard.enabled({}))
        self.assertFalse(guard.enabled(dict(desktopVoiceGuard=guard.REVISION,editorRender=True)))
        self.assertTrue(mix_balance.automatic_enabled(dict(desktopVoiceGuard=guard.REVISION,productionMode='fast')))
        self.assertFalse(mix_balance.automatic_enabled(dict(productionMode='fast')))

    def test_shared_and_missing_but_not_another_actor(self):
        rows=[entry(0,1,0),entry(1,1,.1),entry(2,1,.2,False),entry(3,0,1)]
        self.assertEqual([(r['index'],r['donor']) for r in guard.match(rows)],[(1,0),(2,0)])
        self.assertFalse(guard.match([entry(0,1,0,actor='A'),entry(1,1,0,actor='B')]))

    def test_conflicting_evidence(self):
        self.assertFalse(guard.match([entry(0,1,.7),entry(1,1,-.7),entry(2,1,0,False)]))
        weak=entry(1,1,0,False)
        weak['parts'][1]=np.array([0.,1.])
        self.assertFalse(guard.match([entry(0,1,0),weak]))
        self.assertFalse(guard.match([weak]))
        for flag in ('captionOnly','mixedVoices','editorAudio','opEdKind','sourcePolicyBlocked','preserveOriginalSpeech'):
            self.assertFalse(guard.eligible({flag:True}))

    def test_bind_verified_bytes_and_transcript_together(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'original.wav'
            path.write_bytes(b'fixture')
            donor=dict(id='a',name='A',sourceIndex=0,reference=str(path),language='ja',
                       referenceSHA256=hashlib.sha256(path.read_bytes()).hexdigest(),promptText='original')
            other=dict(id='b',name='B',sourceIndex=1,language='ja')
            saved=dict(profiles=[donor,other],assignments=[dict(index=0),dict(index=1)],
                       speakerCheck=dict(matches=guard.match([entry(0,1,0),entry(1,1,.2,False)])))
            cues=[{},dict(start=6,end=9,cantonese='保留')]
            guard.bind(saved,cues)
            self.assertEqual(saved['profiles'][1],dict(donor,id='b',name='B',sourceIndex=1,identityStatus='acoustic-match',sharedReferenceIndex=0))
            self.assertEqual(cues[1],dict(start=6,end=9,cantonese='保留'))
            saved['profiles'][1]=other
            path.write_bytes(b'changed')
            guard.bind(saved,cues)
            self.assertIs(saved['profiles'][1],other)

    def test_masking_loss_and_clean_mix(self):
        x=np.sin(np.arange(24000)*.071)*6000
        bed=np.sin(np.arange(24000)*.19)*11000
        self.assertEqual(guard.compare_take(x,x+.04*bed)['reason'],'')
        self.assertEqual(guard.compare_take(x,x+bed)['reason'],'weak-mix')
        self.assertEqual(guard.compare_take(x,x*.01)['reason'],'weak-mix')
        self.assertEqual(guard.compare_take(x,x[:100])['reason'],'short-mix')
        self.assertEqual(guard.compare_take(x*0,x)['reason'],'quiet-take')

    def test_no_spent_attempt_replay(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'take.wav'
            path.write_bytes(b'fixture')
            stats={}
            cfg=dict(storage=d,asrModel='local',targetLanguage='yue',_advisoryStats=stats)
            with patch.object(speechcheck,'MAX_ADVISORY_CALLS',1),patch('speechcheck.subprocess.Popen') as process:
                (Path(d)/'desktop-listening-reservations.json').write_text('["spent"]')
                checks=speechcheck.inspect(cfg,d,[dict(cantonese='唔好')],[path],Mock())
                process.assert_not_called()
                self.assertTrue(checks[0]['deferred'])
                self.assertEqual(stats['status'],'asr-incomplete')
            rows,_=speechcheck.advisory_pending(d,[dict(key='spent'),dict(key='other')])
            self.assertEqual(rows,[dict(key='other')])

    def test_only_yue_and_only_eligible_audio(self):
        import worker
        import wave
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/'voice.wav'
            x=(np.sin(np.arange(24000)*.27)*4000).astype('<i2')
            with wave.open(str(p),'wb') as wav:
                wav.setparams((1,2,24000,0,'NONE','not compressed'))
                wav.writeframes(x.tobytes())
            (root/'asr-ready.json').write_text('{}')
            worker.atomic_json(root/'timing.json',[dict(renderedStart=0,index=i+1,renderedAudio=str(p)) for i in range(4)])
            worker.atomic_json(root/'review.json',dict(cues=[dict(cantonese='唔係',**v) for v in [{},{'captionOnly':True},{'mixedVoices':True},{}]]))
            w=Mock()
            w.run.side_effect=lambda cmd:Path(cmd[-1]).write_bytes(p.read_bytes())
            w.atomic_json=worker.atomic_json
            cfg=dict(desktopVoiceGuard=guard.REVISION,ffmpeg='ffmpeg',storage=d)
            track=dict(folder=d,engine='drama3',language='yue',output=p,report=dict(audioFallbacks=[dict(index=4)]))
            with patch('speechcheck.inspect',return_value=[speechcheck.evidence('唔係','係','Cantonese')]) as inspect:
                self.assertEqual(guard.review_tracks(w,cfg,[track],{'drama3:en'}),[])
                self.assertEqual(guard.review_tracks(w,cfg,[track],None)[0]['issues'],[1])
                self.assertEqual(len(inspect.call_args.args[2]),1)
                self.assertEqual(guard.review_tracks(w,cfg,[dict(track,language='en')],None)[0]['issues'],[])
                inspect.assert_called_once()
            with patch('speechcheck.inspect',side_effect=track_control.UserSkipped()):
                with self.assertRaises(track_control.UserSkipped):guard.review_tracks(w,cfg,[track],None)

class MissingSpeechTests(unittest.TestCase):
    def settings(self,**kw):
        from test_basic_flow253 import cfg
        import independent_voices as iv
        return cfg(voiceReferenceWindowRevision=iv.OWN_VOICE_REVISION,voiceStyleMode='clone',
                   desktopVoiceGuard=guard.REVISION,**kw)

    def test_click_only_repairs_one_line_and_keeps_the_other(self):
        from test_basic_flow253 import cue,wav
        import basic_flow,wave
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            click=wav(root/'click.wav',silence=True)
            with wave.open(str(click),'wb') as f:
                f.setparams((1,2,24000,0,'NONE','not compressed'))
                f.writeframes(bytes(1800)+b'\xff\x70'+bytes(1800))
            first=wav(root/'first.wav',.1)
            good=wav(root/'recovered.wav',.4)
            self.assertFalse(guard.sustained(click))
            self.assertTrue(guard.sustained(first))
            script=[cue(),cue(1.2,2.2,'唔好走。',1)]
            with patch('dubbing.gsv_audio',return_value=[good]) as generate:
                for _ in range(2):
                    selected,_=basic_flow.finish(self.settings(),root,script,[first,click],Mock(),Mock())
                    self.assertEqual(selected,[first,good])
                generate.assert_called_once()
                self.assertEqual([c['reviewIndex'] for c in generate.call_args.args[2]],[1])
                self.assertTrue(click.exists())

    def test_failed_reference_skips_identical_retry_and_uses_selected_engine_once(self):
        from test_basic_flow253 import cue,wav
        import basic_flow
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            bad=wav(root/'blank.wav',silence=True)
            good=wav(root/'generic.wav',.6)
            profile=dict(id='r1',reference='',referenceIssue='missing reference')
            config=self.settings(storage=str(root/'store'),failedVoicePolicy='generic',voiceProfiles=[profile])
            with patch('dubbing.gsv_audio',return_value=[good]) as generate:
                for _ in range(2):
                    selected,_=basic_flow.finish(config,root,[cue()],[bad],Mock(),Mock())
                    self.assertEqual(selected,[good])
                generate.assert_called_once()
                req=generate.call_args.args[0]
                self.assertEqual(req['ttsBackend'],'drama3')
                self.assertEqual(req['voiceProfiles'][0]['language'],'yue')
                self.assertEqual(req['_generationGuardRoot'],str(root))

    def test_source_choice_and_preserved_performance(self):
        from test_basic_flow253 import cue,wav
        import basic_flow
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            bad=wav(root/'blank.wav',silence=True)
            cfg=self.settings(storage=str(root/'store'),failedVoicePolicy='source',voiceProfiles=[dict(id='r1',referenceIssue='missing')])
            cs=[cue(),dict(cue(1.3,2.3,'歌曲',1),preserveOriginalSpeech=True,opEdKind='opening')]
            with patch('dubbing.gsv_audio') as generate:
                selected,_=basic_flow.finish(cfg,root,cs,[bad,bad],Mock(),Mock())
                self.assertEqual(selected,[bad,bad])
                generate.assert_not_called()
