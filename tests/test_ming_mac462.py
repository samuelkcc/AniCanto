"""Exercise the opt-in Ming path without loading model weights."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_basic_flow253 import ROOT, wav
sys.path.insert(0, str(ROOT/'scripts'))
import audio_format
import check_ming_mac
import ming3
import take_reuse


class MingPreview(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(dir=ROOT/'temp')
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.voice = wav(self.folder/'reference.wav')
        self.item = dict(text='今日落雨。',profile=dict(reference=str(self.voice),promptText='こんにちは'))
        self.cfg = dict(storage=str(self.folder),targetLanguage='yue',mingRevision=ming3.REVISION)
        (self.folder/'ming3-ready.json').write_text(json.dumps(dict(model=ming3.MODEL,revision=ming3.PIN)))

    def test_scope(self):
        engines = json.loads((ROOT/'Resources/production-contract.json').read_text())['engines']
        self.assertEqual(next(row for row in engines if row['id']=='ming3')['languages'],['yue','zh','en'])
        with patch.object(sys,'platform','win32'):
            with self.assertRaises(ValueError):
                ming3.validate(self.cfg)
        with patch.object(sys,'platform','darwin'):
            self.assertEqual(ming3.validate(self.cfg).name,ming3.MODEL)
            for override in [dict(targetLanguage='ja'),dict(mingRevision='older')]:
                with self.assertRaises(ValueError):
                    ming3.validate(dict(self.cfg,**override))
            (self.folder/'ming3-ready.json').write_text('{}')
            with self.assertRaises(ValueError):
                ming3.validate(self.cfg)

    def test_reference(self):
        args = ming3.inputs(self.item,lambda dialect:dialect)
        self.assertEqual((args['ref_audio'],args['ref_text'],args['text'],args['instruct']),
                         (str(self.voice),'こんにちは','今日落雨。','cantonese'))
        for override in [dict(promptText=' '),dict(mixedReference=True),dict(reference='')]:
            with self.assertRaises(ValueError):
                ming3.inputs(dict(self.item,profile=dict(self.item['profile'],**override)),lambda dialect:dialect)
        self.assertEqual(audio_format.delivery_rate({'ttsBackend':'ming3'}),44100)

    def test_revision_only_changes_ming_identity(self):
        def key(engine,rev):
            return take_reuse.identity(dict(self.cfg,mingRevision=rev),self.item,engine,{})
        self.assertNotEqual(key('ming3','old'),key('ming3','new'))
        self.assertEqual(key('drama3','old'),key('drama3','new'))

    def test_only_known_silence_can_be_excluded(self):
        import numpy as np
        import soundfile as sf
        sr=ming3.RATE
        stored=self.folder/'stored.wav'
        original=np.sin(np.arange(2*sr)*.05)*.24
        padded=np.pad(original,(0,sr))
        sf.write(stored,padded,sr)
        profile=dict(paddingMethod='silence',promptText='明天出發',
                     completeSpeechCoverage=dict(sampleRate=sr,speechFrames=2*sr,paddingFrames=sr))
        self.assertEqual(len(ming3.reference_audio(profile,str(stored))),2*sr)
        self.assertEqual(ming3.reference_audio({},str(stored)),str(stored))
        self.assertEqual(ming3.reference_audio(dict(profile,paddingMethod='source'),str(stored)),str(stored))
        with self.assertRaises(ValueError):
            ming3.reference_audio(dict(profile,promptText='あいうえお'*8),str(stored))
        bank=dict(profile,transcriptSource='natural-voice-bank',naturalReferenceId='generic',
                  completeSpeechCoverage=dict(sampleRate=sr,speechFrames=sr,paddingFrames=sr))
        self.assertEqual(ming3.reference_audio(bank,str(stored)),str(stored))
        padded[-1]=.25
        sf.write(stored,padded,sr)
        self.assertEqual(ming3.reference_audio(profile,str(stored)),str(stored))

    def test_reference_density(self):
        import numpy as np
        import soundfile as sf
        sr=ming3.RATE
        f=self.folder/'short.wav'
        sf.write(f,np.pad(np.sin(np.arange(sr*3//4)*.1)*.23,(0,sr)),sr)
        profile=dict(paddingMethod='silence',promptText='やめて',
                     completeSpeechCoverage=dict(sampleRate=sr,speechFrames=sr*3//4,paddingFrames=sr))
        self.assertEqual(len(ming3.reference_audio(profile,str(f))),sr*3//4)
        with self.assertRaises(ValueError):
            ming3.reference_audio(dict(profile,promptText='あいうえお'*4),str(f))

    def test_duration_outliers_and_short_reply(self):
        import numpy as np
        def check(seconds,text):
            return ming3.waveform_problem(np.sin(np.arange(round(16000*seconds))*.05)*.2,16000,text)
        self.assertIsNone(check(.35,'好'))
        self.assertIsNone(check(1.7,'我等你返嚟'))
        self.assertTrue(check(.4,'我等你返嚟'))
        self.assertTrue(check(12,'嚟啦'))
        self.assertTrue(ming3.waveform_problem(np.zeros(16000),16000,'早晨'))

    def test_advisory_only(self):
        self.assertTrue(check_ming_mac.compare('今日唔落雨','今日落雨')['differences'])
        self.assertFalse(check_ming_mac.compare('今日落雨！','今日落雨')['checkByEar'])
        self.assertTrue(check_ming_mac.compare('未到','')['checkByEar'])


if __name__=='__main__':
    unittest.main()
