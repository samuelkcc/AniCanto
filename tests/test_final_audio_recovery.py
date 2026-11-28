"""Check restoration output and recovery on isolated desktop media."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'Resources')]
import media_progress
import nonverbal
import performance_mix
from performance_fixtures import performance_row

FFMPEG = shutil.which('ffmpeg')


def tool(args):
    return subprocess.check_output([str(arg) for arg in args], stderr=subprocess.STDOUT)


@unittest.skipUnless(FFMPEG, 'FFmpeg is required')
class FinalAudioRecoveryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_many_source_events_keep_clock_and_do_not_leak_outside_windows(self):
        voice, dialogue = (self.root / name for name in ('dub.wav', 'dialogue.wav'))
        tool([FFMPEG, '-v', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono:d=16', voice])
        tool([FFMPEG, '-v', 'error', '-f', 'lavfi', '-i',
              'sine=r=48000:f=500:d=16', '-ac', '2', dialogue])
        events = [dict(start=n*.04, end=n*.04+.021, gain=.4 if n%2 else 1.)
                  for n in range(400)]
        progress = []
        result = performance_mix.mix(dict(ffmpeg=FFMPEG,dialoguePath=dialogue), self.root,
                                     voice, events, tool, lambda *a, **kw: progress.append(kw['voiceMixFraction']))
        import numpy as np
        with wave.open(str(result)) as file:
            self.assertEqual((file.getframerate(), file.getnframes()), (24000, 384000))
            pcm = np.frombuffer(file.readframes(file.getnframes()), dtype='<i2')
        self.assertGreater(np.max(np.abs(pcm[:504])), 1000)
        self.assertLess(np.max(np.abs(pcm[960:1464])), np.max(np.abs(pcm[:504])))
        self.assertEqual(np.max(np.abs(pcm[510:900])), 0)
        self.assertEqual(np.max(np.abs(pcm[-400:])), 0)
        self.assertTrue(progress)
        self.assertEqual(sorted(set(progress)), progress)
        self.assertFalse(list(self.root.glob('*.partial.*')))

    def test_optional_failure_keeps_the_verified_dub_and_reports_omission(self):
        voice = self.root / 'saved.wav'
        voice.write_bytes(b'saved')
        rows = [performance_row(start=1., duration=.5, laughter=.9, speech=.15)]
        cfg = dict(duration=3, dialoguePath='unused', executable='unused')
        with patch.object(nonverbal,'classification',return_value=rows), \
             patch.object(performance_mix,'mix',side_effect=RuntimeError('no output-time advance')):
            result = nonverbal.restore(cfg,self.root,[],voice,tool,lambda *a, **kw: None)
        self.assertEqual(result,voice)
        self.assertEqual(voice.read_bytes(),b'saved')
        report = json.loads((self.root/'nonverbal-report.json').read_text())
        self.assertEqual(report['restoreStatus'],'fallback')
        self.assertEqual(report['events'],[])
        self.assertEqual(len(report['omittedEvents']),1)
        self.assertTrue(any(row['code']=='performance-mix-fallback'
                            for row in __import__('review_notices').project(self.root)))

    def test_progress_parser_ignores_missing_invalid_and_duplicate_clocks(self):
        path=self.root/'progress'
        self.assertEqual(media_progress.output_time(path),0)
        path.write_bytes(b'bad=1\nout_time_us=N/A\nout_time_us=120\nout_time_us=120\nout_time_us=42\n')
        self.assertEqual(media_progress.output_time(path),120)

    def test_duplicate_output_time_cannot_keep_a_stalled_child_alive(self):
        path=self.root/'progress'
        reports=[]
        with patch.object(media_progress.subprocess,'Popen') as launch, \
             patch.object(media_progress,'output_time',return_value=1_000_000), \
             patch.object(media_progress.time,'monotonic',side_effect=[0,1,2,3]):
            child=launch.return_value
            child.communicate.side_effect=[
                subprocess.TimeoutExpired('ffmpeg',1),
                subprocess.TimeoutExpired('ffmpeg',1),
                (None,b''),
            ]
            child.poll.return_value=None
            with self.assertRaisesRegex(RuntimeError,'did not advance'):
                media_progress.run(['ffmpeg'],path,reports.append,lambda:None,idle_seconds=2)
            child.kill.assert_called_once()
        self.assertEqual(reports,[1.])
