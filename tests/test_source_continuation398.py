"""Exercise actual desktop recovery and cue producers beyond the old mobile cap."""
import json
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Resources'))
import dialogue
import source_clock_recovery as clock


class DesktopContinuation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.job = Path(self.temp.name)
        self.calls = 0
        self.row = dict(start=0, end=330, text='bad clock',
                        words=[dict(start=0, end=330, word='bad clock', probability=.1)])
        self.cfg = dict(sourceClockRecoveryRevision=clock.REVISION,
                        duration=330, sourceLanguage='ja')

    def run_recovery(self):
        def failed_decode(*args, **kwargs):
            self.calls += 1
            raise RuntimeError('Injected bounded recognition failure')
        return clock.repair(SimpleNamespace(transcribe=failed_decode), range(330 * 16000), [self.row],
                            self.cfg, self.job, lambda *args: None)

    def test_short_unknown_interval_does_not_disable_other_windows(self):
        row = dict(self.row, end=16, words=[dict(start=0, end=16, word='bad clock')])
        samples = range(17 * 16000)
        unknown = [dict(start=15, end=16)]
        received = []
        model = SimpleNamespace(transcribe=lambda audio, **kwargs: (received.append(audio) or [], None))
        result = clock.repair(model, samples, [row], dict(self.cfg, duration=17), self.job,
                              lambda *args: None, unknown)
        self.assertEqual(received, [samples[:round(8.35 * 16000)]])
        self.assertTrue(all(r['sourceClockUnconfirmed'] for r in result))

    def test_authored_gap_requires_owned_audio_and_keeps_spent_attempt(self):
        with wave.open(str(self.job/'japanese-original.wav'), 'wb') as audio:
            audio.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            audio.writeframes(b'\xaa\x00' * 16000 * 10)
        captions = [dict(start=2, end=4, text='下次再見'), dict(start=6, end=8, text='快跟我走')]
        spans = [dict(start=2, end=3.9), dict(start=6.1, end=7.5)]
        unknown = [dict(start=7, end=7.1)]
        word = SimpleNamespace(start=.6, end=1.8, word='また会いましょう', probability=.98)
        def decode(*args, **kwargs):
            self.calls += 1
            return [SimpleNamespace(words=[word])], None
        model = SimpleNamespace(transcribe=decode)
        cfg = dict(self.cfg, duration=10)
        def recover():
            return clock.recover_caption_windows(model, range(10*16000), [], captions, spans, cfg,
                                                 self.job, lambda *args: None, unknown)
        rows = recover()
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]['start'], 2.25)
        self.assertAlmostEqual(rows[0]['end'], 3.45)
        self.assertEqual(recover(), rows)
        self.assertEqual(self.calls, 1)

    def test_caption_lag_uses_only_confirmed_words_and_reuses_the_same_window(self):
        import desktop_voice_guard
        with wave.open(str(self.job/'japanese-original.wav'), 'wb') as out:
            out.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            out.writeframes(b'\xaa\x00' * 16000 * 6)
        word = SimpleNamespace(start=.25,end=1.5,word='ここにいるよ',probability=.92)
        def decode(*args,**kwargs):
            self.calls+=1
            return [SimpleNamespace(words=[word])],None
        spans=[dict(start=1.88,end=3.3)]
        def attempt(config,unknown=(),speech=spans):
            return clock.recover_caption_windows(SimpleNamespace(transcribe=decode), range(6*16000),
                [],[dict(start=2,end=4,text='我喺度')],speech,config,self.job,lambda *args:None,unknown)
        old=dict(self.cfg,duration=6)
        new=dict(old,desktopVoiceGuard=desktop_voice_guard.REVISION)
        self.assertEqual(attempt(old),[])
        self.assertAlmostEqual(attempt(new)[0]['start'],1.9)
        self.assertEqual(attempt(new,[dict(start=1.95,end=2.1)]),[])
        self.assertEqual(attempt(new,speech=[dict(start=2.15,end=3.3)]),[])
        self.assertEqual(self.calls,1)

    def test_unknown_windows_continue_and_keep_original_cues(self):
        rows = self.run_recovery()
        self.assertEqual(len(rows), 42)
        self.assertEqual(self.calls, clock.MAX_WINDOWS)
        self.assertEqual(sum(r['end'] - r['start'] for r in rows), 330)
        cues = dialogue.build_cues(rows, [], [], 330)
        self.assertEqual(len(cues), 42)
        self.assertTrue(all(c['preserveOriginalSpeech'] and c['sourceClockUnconfirmed'] for c in cues))
        self.assertTrue(all(c['japanese'] == '' and c['cantonese'] == '' for c in cues))

    def test_cached_resume_preserves_spent_ledger_and_adds_no_call(self):
        first = self.run_recovery()
        path = self.job / 'source-clock-recovery.json'
        before = path.read_bytes()
        self.assertEqual(self.run_recovery(), first)
        self.assertEqual(self.calls, clock.MAX_WINDOWS)
        self.assertEqual(path.read_bytes(), before)

    def test_missing_result_with_spent_budget_does_not_restart(self):
        self.run_recovery()
        path = self.job / 'source-clock-recovery.json'
        ledger = json.loads(path.read_text())
        ledger['windows'].pop(next(iter(ledger['windows'])))
        path.write_text(json.dumps(ledger))
        before = path.read_bytes()
        rows = self.run_recovery()
        self.assertEqual(len(rows), 42)
        self.assertEqual(self.calls, clock.MAX_WINDOWS)
        self.assertEqual(path.read_bytes(), before)
        self.assertTrue(all(r['sourceClockUnconfirmed'] for r in rows))


if __name__ == '__main__':
    unittest.main()
