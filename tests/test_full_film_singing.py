"""Verify frozen song-analysis calls, caption boundaries and decoded mix audio."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import full_film_singing as singing

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / 'dist/AniCanto.app/Contents/Resources/bin'


def score(start, singing, speech, music=.9):
    return dict(start=start, duration=2, singing=singing, choir_singing=0, speech=speech, music=music)


class FullFilmSingingTests(unittest.TestCase):
    def test_speech_and_music_have_independent_evidence(self):
        rows = [score(i, .65, .05) for i in range(0, 10, 2)]
        rows += [score(i, .05, .8) for i in range(10, 18, 2)]
        rows += [score(i, .7, .7) for i in range(18, 24, 2)]
        self.assertEqual(singing.ranges(rows, 24), ([dict(start=0, end=10)], [dict(start=18, end=24)]))

    def test_resume_keeps_completed_and_reserved_classifier_calls(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            video = root / 'original.mp4'
            video.write_bytes(b'isolated source identity')
            config = dict(fullFilmSinging=True, video=str(video), startOffset=10, duration=240,
                          sourceAudioStream=3, executable='classifier', ffmpeg='ffmpeg')
            seen = []

            def run(argv):
                seen.append(argv)
                if argv[0] == 'classifier':
                    return json.dumps([score(i, .7, .05) for i in range(0, 120, 2)])

            marker = root / singing.REVISION
            marker.mkdir()
            (marker / '1.json').write_text('{"status":"reserved"}')
            singing.prepare(config, root, run, lambda *a:None)
            first = list(seen)
            self.assertEqual(len(first), 2)
            self.assertIn('0:3', first[0])
            self.assertEqual(config['_fullFilmSongs'], [dict(start=0, end=120)])
            singing.prepare(config, root, run, lambda *a:None)
            self.assertEqual(seen, first)
            result = json.loads((root / 'full-film-singing.json').read_text())
            self.assertEqual((result['unavailableWindows'], result['newClassifierCalls']), (1, 0))

    def test_crossing_caption_keeps_full_clock_and_interior_cue_keeps_lyric(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cfg = {'_fullFilmSongs':[dict(start=2,end=14)]}
            cues = [dict(start=1,end=3,text='Dialogue'),dict(start=5,end=8,text='Lyric')]
            (root / 'subtitle-context.json').write_text(json.dumps(cues))
            singing.apply(cfg,cues,root)
            self.assertEqual(cfg['_fullFilmSongs'], [dict(start=3,end=14)])
            self.assertNotIn('preserveOriginalSpeech',cues[0])
            self.assertEqual(cues[1]['originalSongCaption'],'Lyric')

    def test_original_mix_replaces_the_bed_only_under_the_rendered_dub(self):
        import numpy as np
        import soundfile as sf
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, bed = root/'source.wav', root/'bed.wav'
            for path, level in ((source,.2),(bed,.1)):
                sf.write(path,np.full((48000*4,2),level,dtype='float32'),48000,subtype='FLOAT')
            hints = [dict(start=.25,end=3.5,speechStart=.5,speechEnd=3)]
            (root/'timing.json').write_text(json.dumps([dict(index=1,renderedStart=1.25,renderedEnd=2.75,renderedSeconds=1.5)]))
            config = dict(video=str(source),ffmpeg=str(BIN/'ffmpeg'),duration=4,_fullFilmMixed=[dict(start=1,end=2.5)])
            output = singing.mix_background(config,root,bed,hints,lambda argv:subprocess.check_output([str(x) for x in argv]))
            self.assertNotEqual(output,bed)
            samples,_ = sf.read(output,always_2d=True)
            self.assertEqual(samples.shape,(192000,2))
            for moment,expected in ((.75,.1),(1.1,.1),(1.5,.2),(2.25,.2),(2.65,.1)):
                np.testing.assert_allclose(samples[round(moment*48000)],expected,atol=.00004)


class DesktopSourceContinuationTests(unittest.TestCase):
    def test_pcm_seek_guard_and_short_tail_keep_verified_audio(self):
        import numpy as np
        from unittest.mock import patch
        from source_pcm_windows import checked

        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'source.wav';source.write_bytes(b'source')
            cfg=dict(video=str(source),duration=10/16000,sourceAudioStream=2,ffmpeg='ffmpeg')
            clips=iter(([1,2,3,4,5,6],[7,8,9,10]))
            durations=[]
            def run(argv):
                durations.append(float(argv[argv.index('-t')+1]))
                return np.asarray(next(clips),dtype='<f4').tobytes()

            with patch('source_pcm_windows.WINDOW',5),patch('source_pcm_windows.TOLERANCE',2),patch('source_pcm_windows.TAIL_TOLERANCE',2):
                audio,verified,unknown=checked(cfg,root,b'',run)
                cached=checked(cfg,root,b'',run)

            self.assertEqual(durations,[7/16000,5/16000])
            self.assertEqual(verified,[dict(start=0,end=9/16000)])
            self.assertEqual(unknown,[dict(start=9/16000,end=10/16000)])
            np.testing.assert_array_equal(audio,[1,2,3,4,5,7,8,9,10,0])
            np.testing.assert_array_equal(cached[0],audio)
            self.assertEqual(cached[1:],(verified,unknown))

    def test_incomplete_pcm_keeps_the_full_unknown_interval_and_reuses_other_windows(self):
        import numpy as np
        from unittest.mock import patch
        from source_pcm_windows import checked
        from dialogue import build_cues
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'source.wav';source.write_bytes(b'source')
            config=dict(video=str(source),duration=15/16000,sourceAudioStream=2,ffmpeg='ffmpeg')
            calls=[]
            def run(argv):
                calls.append(argv)
                return np.array([1,2,3,4,5] if len(calls)!=2 else [1,2],dtype='<f4').tobytes()
            with patch('source_pcm_windows.TOLERANCE',0),patch('source_pcm_windows.WINDOW',5):
                audio,valid,unknown=checked(config,root,b'',run)
                restored,reused,still_unknown=checked(config,root,b'',run)
            self.assertEqual(len(calls),3)
            self.assertTrue(all('0:2' in argv for argv in calls))
            self.assertEqual(unknown,[dict(start=5/16000,end=10/16000)])
            self.assertEqual((valid,unknown),(reused,still_unknown))
            np.testing.assert_array_equal(audio,restored)
            cue=build_cues([dict(unknown[0],words=[],sourceClockRecoveryIncomplete=True,incompletePCM=True)],[],[],config['duration'])[0]
            self.assertEqual(cue['sourceClockFallback'],'incomplete-source-pcm')
            self.assertTrue(cue['preserveOriginalSpeech'])

    def test_cantonese_uses_compact_source_evidence_and_protects_quotes(self):
        from hk_spoken_style import COMPACT_REVISION, compact_hints, source_weather
        cfg=dict(compactCantoneseRevision=COMPACT_REVISION)
        self.assertEqual(len(compact_hints(cfg,'剛才喝酒，現在下小雨嗎？','zh')),2)
        self.assertEqual(compact_hints(cfg,'佢唱《下雨》','yue'),[])
        self.assertEqual(source_weather(cfg,'唔會下大雨','大雨が降らない','ja'),'唔會落大雨')
        self.assertEqual(source_weather(cfg,'《下雨》','雨が降る','ja'),'《下雨》')
        self.assertEqual(source_weather(cfg,'會下雨','曇り','ja'),'會下雨')
