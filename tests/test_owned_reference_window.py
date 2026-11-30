"""Test source ownership through the actual desktop reference producer."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'windows'), str(ROOT / 'Resources')]
import independent_voices as iv
from dialogue import build_cues, recover_caption_references
from desktop_state import Store, read


class OwnedReferenceWindow(unittest.TestCase):
    def test_rescues_owned_segment_without_moving_delivery_or_using_a_neighbour(self):
        cfg = dict(duration=15, voiceReferenceWindowRevision=iv.OWN_VOICE_REVISION)
        subtitles = [dict(start=2.3, end=4.5, text='你睇清楚。')]
        spoken = dict(start=2.1, end=4.3, text='よく見てくれ。', words=[])
        spans = [dict(start=2.5, end=4.2)]
        for segments, captions, settings, accepted in (
            ([spoken], subtitles, cfg, True),
            ([spoken, dict(start=4.3, end=4.8, text='いいよ。', words=[])], subtitles, cfg, False),
            ([dict(spoken, sourceClockUnconfirmed=True)], subtitles, cfg, False),
            ([dict(spoken, text='はははははは')], subtitles, cfg, False),
            ([spoken], [dict(subtitles[0], text='♪ 你睇清楚。')], cfg, False),
            ([spoken], subtitles, dict(cfg, opRanges=[dict(start=0, end=2.2, kind='OP')]), False),
        ):
            with self.subTest(segments=segments, captions=captions, settings=settings):
                cues = build_cues(segments, spans, captions, cfg['duration'])
                before = copy.deepcopy(cues)
                recover_caption_references(cues, captions, segments, settings)
                if accepted:
                    self.assertEqual(iv.reference_window(cfg, cues[0], cfg['duration']), (2.1, 4.3, True))
                    for field in ('start', 'end', 'speechStart', 'speechEnd', 'deliveryEnd', 'subtitleHint'):
                        self.assertEqual(cues[0][field], before[0][field])
                else:
                    self.assertEqual(cues, before)

    def test_confirmed_clock_keeps_context_inside_cue(self):
        cfg = dict(voiceReferenceWindowRevision=iv.WINDOW_REVISION)
        for cue, expected in [
            (dict(start=1, end=2, speechStart=1.2, speechEnd=1.7), (1.14, 1.8, True)),
            (dict(start=1, end=2, speechStart=1.01, speechEnd=1.99), (1, 2, True)),
            (dict(start=3, end=4, speechStart=3.3, speechEnd=3.6), (3.24, 3.7, True)),
        ]:
            with self.subTest(cue=cue):
                a, b, confirmed = iv.reference_window(cfg, cue, 20)
                self.assertAlmostEqual(a, expected[0])
                self.assertAlmostEqual(b, expected[1])
                self.assertEqual(confirmed, expected[2])

    def test_invalid_or_unknown_hints_use_the_own_cue(self):
        cfg = dict(voiceReferenceWindowRevision=iv.WINDOW_REVISION)
        for hints in [dict(), dict(speechStart=None, speechEnd=None),
                      dict(speechStart=3, speechEnd=4), dict(speechStart=-1, speechEnd=.5),
                      dict(speechStart=.8, speechEnd=.2), dict(speechStart=float('nan'), speechEnd=.8),
                      dict(speechStart=.1, speechEnd=float('inf')),
                      dict(speechStart=.2, speechEnd=.8, sourceClockUnconfirmed=True)]:
            with self.subTest(hints=hints):
                self.assertEqual(iv.reference_window(cfg, dict(start=0, end=1, **hints), 10), (0, 1, False))

    def test_actual_pcm_does_not_read_a_different_adjacent_interval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sr = 16000
            t = np.arange(4 * sr) / sr
            audio = np.where(t < 1, .2*np.sin(2*np.pi*220*t), .2*np.sin(2*np.pi*110*t)).astype('float32')
            source = root/'source.wav'
            sf.write(source, audio, sr, subtype='FLOAT')
            cues = [dict(id='first', start=0, end=1, speechStart=1.2, speechEnd=1.8)]
            before = copy.deepcopy(cues)
            cfg = dict(audio=str(source), job=str(root), storage=str(root), cues=cues,
                       productionMode='normal', voiceReferencePaddingRevision=iv.PADDING_REVISION342,
                       voiceReferenceIdentityRevision=iv.IDENTITY_REVISION379,
                       voiceReferenceWindowRevision=iv.WINDOW_REVISION)
            with patch('reference_padding.pad', side_effect=AssertionError('Do not borrow external audio')):
                iv.prepare(cfg, Mock())
            profile = read(root/'independent-voices.json')['profiles'][0]
            pcm, rate = sf.read(profile['reference'], dtype='float32')
            np.testing.assert_allclose(pcm[:sr], audio[:sr], atol=1/32768)
            self.assertTrue(np.all(pcm[sr:] == 0))
            self.assertEqual(rate, sr)
            receipt = read(Path(profile['reference']).with_name('source.json'))
            self.assertEqual(receipt['range'], [0, 1])
            self.assertEqual(receipt['cueID'], 'first')
            self.assertFalse(receipt['usesSpeechClock'])
            self.assertEqual(receipt['sourceSHA256'], hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual(receipt['referenceSHA256'], profile['referenceSHA256'])
            self.assertEqual(cues, before)

    def test_absent_policy_retains_legacy_ranges_and_separate_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'source.wav'
            sf.write(source, np.ones(4*16000, dtype='float32')*.1, 16000)
            cfg = dict(audio=str(source), job=str(root), storage=str(root),
                       cues=[dict(start=0, end=1, speechStart=1.2, speechEnd=1.8)],
                       productionMode='normal', voiceReferencePaddingRevision=iv.PADDING_REVISION342)
            iv.prepare(cfg, Mock())
            old = read(root/'independent-voices.json')['profiles'][0]
            self.assertAlmostEqual(old['referenceRanges'][0][0], 1.2)
            cfg['voiceReferenceWindowRevision'] = iv.WINDOW_REVISION
            iv.prepare(cfg, Mock())
            new = read(root/'independent-voices.json')['profiles'][0]
            self.assertEqual(new['referenceRanges'], [[0, 1]])
            self.assertNotEqual(new['reference'], old['reference'])

    def test_new_request_freezes_policy_and_resume_preserves_old_bytes(self):
        for mode in ['basic', 'expert']:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source = root/'fixture.mkv'
                source.write_bytes(b'isolated fixture')
                store = Store(root)
                store.mode = mode
                store.add([source])
                row = store.queue[0]
                path = store.submit(row)
                current = read(path)
                expected = iv.OWN_VOICE_REVISION if mode == 'basic' else iv.WINDOW_REVISION
                self.assertEqual(current['voiceReferenceWindowRevision'], expected)
                current.pop('voiceReferenceWindowRevision')
                current.update(recoverySpentSeconds=49, testAttempts={'reference': 2})
                path.write_text(json.dumps(current))
                before = path.read_bytes()
                row['status'] = 'paused'
                self.assertEqual(store.submit(row), path)
                self.assertEqual(path.read_bytes(), before)

    def test_new_policy_resolves_small_join_and_keeps_engine_limit(self):
        def turn(start, end, text):
            return dict(start=start, end=end, sourceVoiceStart=start, sourceVoiceEnd=end,
                        japanese=text, timingSource='japanese-audio')
        first, second = turn(1, 2.005, '待って'), turn(1.995, 3, 'わかった')
        cfg = dict(voiceReferenceWindowRevision=iv.OWN_VOICE_REVISION)
        joins = iv.source_neighbors([first, second], resolve_join=True)
        self.assertEqual(iv.reference_window(cfg, first, 20, joins[0]), (1, 2, True))
        self.assertEqual(iv.reference_window(cfg, second, 20, joins[1]), (2, 3, True))
        with self.assertRaisesRegex(ValueError, iv.MISSING_SPEECH_CLOCK):
            iv.reference_window(cfg, first, 20, iv.source_neighbors([first, second])[0])
        larger = turn(1.75, 3, 'わかった')
        with self.assertRaisesRegex(ValueError, iv.MISSING_SPEECH_CLOCK):
            iv.reference_window(cfg, first, 20, iv.source_neighbors([first, larger], True)[0])
        long = turn(2, 12.8, '続きの台詞')
        with self.assertRaisesRegex(ValueError, iv.LONG_SPEECH_REFERENCE):
            iv.reference_window(cfg, long, 20)
        engine = dict(cfg, ttsBackend='drama3', drama3Model='drama3-35b-4bit')
        self.assertEqual(iv.reference_window(engine, long, 20), (2, 12.8, True))

    def test_measured_policy_uses_words_and_rejects_caption_clock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'source.wav'
            rate = 16000
            audio = np.linspace(-.2,.2,rate*5,dtype='float32')
            sf.write(source, audio, rate, subtype='FLOAT')
            segments = [dict(words=[dict(start=.8,end=1.2,word='こんにちは。')]),
                        dict(words=[dict(start=3.1,end=3.8,word='さようなら。')])]
            cues = build_cues(segments, [], [], duration=5)
            self.assertEqual(len(cues), 2)
            cues.insert(1, dict(start=1.6,end=2.2,speechStart=1.6,speechEnd=2.2,
                                sourceClockFallback='authored-subtitle-display',sourceClockUnconfirmed=True))
            cfg = dict(audio=str(source), job=str(root), storage=str(root), cues=cues,
                       productionMode='normal', voiceReferenceWindowRevision=iv.MEASURED_WINDOW_REVISION)
            iv.prepare(cfg, Mock())
            first, caption, last = read(root/'independent-voices.json')['profiles']
            for profile,(start,end),cue in [(first,(.8,1.2),cues[0]),(last,(3.1,3.8),cues[2])]:
                with self.subTest(cue=cue):
                    receipt = read(Path(profile['reference']).with_name('source.json'))
                    self.assertEqual(receipt['windowRevision'], iv.MEASURED_WINDOW_REVISION)
                    self.assertAlmostEqual(receipt['range'][0],start)
                    self.assertAlmostEqual(receipt['range'][1],end)
                    pcm,_ = sf.read(profile['reference'], dtype='float32')
                    start_sample,end_sample = round(start*rate),round(end*rate)
                    np.testing.assert_allclose(pcm[:end_sample-start_sample],audio[start_sample:end_sample],atol=1/32768)
                    self.assertTrue(np.all(pcm[end_sample-start_sample:]==0))
                    self.assertEqual(iv.cue_wording(cue,profile,'ja',iv.MEASURED_WINDOW_REVISION),cue['japanese'])
            self.assertEqual(caption['reference'],'')
            self.assertEqual(caption['referenceIssue'],iv.MISSING_SPEECH_CLOCK)

    def test_complete_source_bounds_survive_shorter_placement_and_protect_neighbors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rate = 16000
            samples = np.zeros(12*rate, dtype='float32')
            samples[rate:2*rate] = -.15
            samples[2*rate:3*rate] = .31
            samples[5*rate:6*rate] = .12
            source = root/'source.wav'
            sf.write(source, samples, rate, subtype='FLOAT')
            segments = [dict(words=[dict(start=a,end=b,word='こんにちは。')]) for a,b in [(1,2),(2,3)]]
            cues = build_cues(segments, [], [], duration=12)
            self.assertAlmostEqual(cues[0]['end'], 1.94)
            with self.assertRaisesRegex(ValueError, iv.MISSING_SPEECH_CLOCK):
                iv.reference_window(dict(voiceReferenceWindowRevision=iv.COMPLETE_WINDOW_REVISION), cues[0], 12)
            cues += [dict(start=5.15,end=5.85,sourceVoiceStart=5,sourceVoiceEnd=6,timingSource='japanese-audio'),
                     dict(start=7,end=8,sourceVoiceStart=7,sourceVoiceEnd=8.1,timingSource='japanese-audio'),
                     dict(start=8,end=9,sourceVoiceStart=8,sourceVoiceEnd=9,timingSource='japanese-audio'),
                     dict(start=10,end=11,sourceVoiceStart=10,sourceVoiceEnd=11,timingSource='authored-display-clock-fallback')]
            before = copy.deepcopy(cues)
            cfg = dict(audio=str(source),job=str(root),storage=str(root),cues=cues,productionMode='fast',
                       voiceReferenceWindowRevision=iv.SOURCE_WINDOW_REVISION)
            iv.prepare(cfg, Mock())
            profiles = read(root/'independent-voices.json')['profiles']
            for profile,(start,end) in zip(profiles, [(1,2),(2,3),(5,6)]):
                pcm,_ = sf.read(profile['reference'], dtype='float32')
                np.testing.assert_allclose(pcm[:rate],samples[start*rate:end*rate],atol=1/32768)
                self.assertTrue(np.all(pcm[rate:]==0))
                self.assertEqual(profile['referenceRanges'], [[start,end]])
            self.assertEqual([p['referenceIssue'] for p in profiles[3:]], [iv.MISSING_SPEECH_CLOCK]*3)
            self.assertEqual(cues,before)

    def test_complete_policy_retains_end_and_rejects_unusable_spans(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rate = 16000
            audio = np.zeros(24*rate,dtype='float32')
            audio[rate:11*rate] = .08
            audio[10*rate:11*rate] = -.15
            audio[11*rate:12*rate] = .30
            audio[12*rate:12*rate+2560] = .12
            source = root/'source.wav'
            sf.write(source,audio,rate,subtype='FLOAT')
            def cue(start,end,**extra):
                return dict(start=start,end=end,sourceVoiceStart=start,sourceVoiceEnd=end,**extra)
            cfg = dict(audio=str(source),job=str(root),storage=str(root),
                       cues=[cue(1,11),cue(12,12.16),cue(1,11.001),cue(23,24.25),cue(13,14)],
                       productionMode='normal',voiceReferenceWindowRevision=iv.COMPLETE_WINDOW_REVISION,
                       voiceReferenceIdentityRevision=iv.IDENTITY_REVISION379)
            iv.prepare(cfg,Mock())
            long,short,*rejected = read(root/'independent-voices.json')['profiles']
            long_ref,_ = sf.read(long['reference'],dtype='float32')
            short_ref,_ = sf.read(short['reference'],dtype='float32')
            np.testing.assert_allclose(long_ref,audio[rate:11*rate],atol=1/32768)
            np.testing.assert_allclose(short_ref[:2560],audio[12*rate:12*rate+2560],atol=1/32768)
            self.assertEqual(len(short_ref),round(3.1*rate))
            self.assertTrue(np.all(short_ref[2560:]==0))
            self.assertEqual([r['referenceIssue'] for r in rejected],
                             [iv.LONG_SPEECH_REFERENCE,iv.INCOMPLETE_SPEECH_REFERENCE,iv.INCOMPLETE_SPEECH_REFERENCE])
            self.assertTrue(all(not r['reference'] for r in rejected))
            self.assertEqual(iv.reference_window(dict(cfg,voiceReferenceWindowRevision=iv.MEASURED_WINDOW_REVISION),cue(1,11),24),(1,9,True))
            self.assertEqual(iv.cue_wording(dict(cue(1,11),primarySource={'text':'こんにちは。'}),long,'ja',iv.COMPLETE_WINDOW_REVISION),'')

            ffmpeg = shutil.which('ffmpeg')
            if ffmpeg:
                import engine_reference
                source_profile = dict(long,promptText='こんにちは。')
                run = lambda cmd: subprocess.run(cmd,check=True,capture_output=True)
                conditioned = engine_reference.prepare(dict(cfg,ffmpeg=ffmpeg,ttsBackend='drama3'),root,source_profile,run)
                pcm,engine_rate = sf.read(conditioned['reference'],dtype='float32')
                self.assertEqual(len(pcm),10*engine_rate)
                self.assertLess(float(np.mean(pcm[-engine_rate//2:])),0)

    def test_child_request_and_cache_include_clock_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'source.wav'
            sf.write(source, np.ones(4*16000, dtype='float32')*.1, 16000)
            cues = [dict(start=0, end=1, speechStart=.2, speechEnd=.7, japanese='こんにちは。')]
            cfg = dict(storage=str(root), dialoguePath=str(source), productionMode='normal',
                       voiceReferenceWindowRevision=iv.WINDOW_REVISION,
                       voiceReferencePaddingRevision=iv.PADDING_REVISION342,
                       voiceReferenceIdentityRevision=iv.IDENTITY_REVISION379)
            requests = []
            def child(parent, action, request, emit):
                self.assertEqual(action, 'independent-voices')
                self.assertEqual(request['voiceReferenceWindowRevision'], iv.WINDOW_REVISION)
                requests.append(copy.deepcopy(request))
                iv.prepare(request, emit)
            def transcribe(parent, job, profiles, model, emit):
                for profile in profiles:
                    profile['promptText'] = 'こんにちは。'
            with patch('dubbing.model_job', side_effect=child), patch('speakers.transcribe_profiles', side_effect=transcribe), patch('model_catalog.selected', return_value='whisper-small'):
                iv.assign(cfg, root, cues, Mock())
                first = read(root/'independent-voices.json')['profiles'][0]
                iv.assign(cfg, root, cues, Mock())
                self.assertEqual(len(requests), 1)
                cues[0]['sourceClockUnconfirmed'] = True
                iv.assign(cfg, root, cues, Mock())
                last = read(root/'independent-voices.json')['profiles'][0]
                self.assertEqual(len(requests), 2)
                self.assertNotEqual(first['reference'], last['reference'])
                self.assertEqual(last['referenceRanges'], [[0, 1]])


if __name__ == '__main__':
    unittest.main()
