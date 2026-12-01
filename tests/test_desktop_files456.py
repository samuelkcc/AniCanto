import array
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'studio'))
from backend import Studio
from speech_duration import confirmed_lead


class FileImport(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.studio = Studio(self.folder / 'data')

    def file(self, name):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b'test')
        return str(path)

    def add(self, *paths, selected=None):
        return self.studio.dispatch('add-files', dict(paths=list(paths), selected=selected))

    def test_batch_and_language_tracks(self):
        a, b, sc, tc, srt = map(self.file, ['A.mkv', 'B.mp4', 'a.sc.ass', 'A.tc.vtt', 'B.srt'])
        state = self.add(sc, b, srt, a, tc)
        rows = {r['video']: r for r in state['queue']}
        self.assertEqual(rows[a]['externalSubtitleFiles'], [sc, tc])
        self.assertEqual(rows[b]['externalSubtitle'], srt)
        self.assertEqual(state['importResult']['issues'], [])
        self.studio.dispatch('set-external-subtitle', dict(id=rows[a]['id'], path=tc))
        self.assertEqual(Studio(self.folder / 'data').row(rows[a]['id'])['externalSubtitle'], tc)

    def test_ambiguous_locked_and_manual(self):
        a, other, srt, renamed = map(self.file, ['A.mkv', 'other/A.mp4', 'A.srt', 'translated.srt'])
        state = self.add(a, srt, other)
        self.assertEqual(state['importResult']['issues'][0][1], 'Multiple matching videos')
        self.assertTrue(all('externalSubtitle' not in r for r in state['queue']))
        ident = state['selected']
        self.assertEqual(self.add(renamed, selected=ident)['importResult']['linked'], [ident])
        self.studio.row(ident)['status'] = 'paused'
        self.assertEqual(self.add(a, srt)['importResult']['issues'][0][1], 'Subtitle source is locked')
        self.assertEqual(self.studio.row(ident)['externalSubtitle'], renamed)

    def test_missing_unrelated_file_does_not_block_video(self):
        state = self.add(self.file('C.mov'), self.file('D.srt'))
        self.assertEqual(len(state['queue']), 1)
        self.assertEqual(state['importResult']['issues'][0][1], 'No matching video')


class ConfirmedLead(unittest.TestCase):
    def test_noise_prefix_and_quiet_speech(self):
        for level, trim in [(2, 280), (25, 0)]:
            pcm = array.array('h', [level] * 300 + [800] * 500)
            onset, actual = confirmed_lead(pcm.tobytes(), 1000)
            self.assertEqual(actual, trim)
            self.assertEqual(onset, 300 if trim else 0)

class MixDelivery(unittest.TestCase):
    def test_saved_take_is_recovered_and_placed_from_measured_audio(self):
        import json
        import subprocess
        import wave
        from unittest.mock import Mock, patch
        import fast_mode
        import repair_permissions
        from test_basic_flow253 import cfg, cue
        from speech_duration import MIX_REVISION

        with tempfile.TemporaryDirectory() as folder:
            job = Path(folder)
            take = job / 'saved.wav'
            rate = 24000
            pcm = array.array('h', [2] * 7200 + [1200, -1200] * 6000)
            with wave.open(str(take), 'wb') as audio:
                audio.setparams((1, 2, rate, 0, 'NONE', ''))
                audio.writeframes(pcm.tobytes())
            c = cfg(mixOnsetRevision=MIX_REVISION)
            line = dict(cue(a=.5, b=1.5), japanese='Test', timingSource='japanese-audio', sourceVoiceStart=.5, sourceVoiceEnd=1.5)
            repair_permissions.capture(c, job, [line], [take])
            def run(args):
                return subprocess.check_output(list(map(str, args)))
            with patch('dubbing.gsv_audio', side_effect=AssertionError('Unexpected model call')):
                output, _ = fast_mode.synthesize(c, job, [line], run, Mock(), generated_paths=[job/'missing.wav'])
            row = json.loads((job/'timing.json').read_text())[0]
            self.assertFalse(row['skipped'])
            self.assertAlmostEqual(row['placedTakeOnset'], .52, places=2)
            with wave.open(str(output)) as audio:
                samples = array.array('h', audio.readframes(audio.getnframes()))
                first = next(i for i, sample in enumerate(samples) if abs(sample) > 100)
                self.assertAlmostEqual(first/audio.getframerate(), .52, delta=.02)
