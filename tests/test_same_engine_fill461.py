"""Test the new missing-voice permission with independent inputs."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_basic_flow253 import ROOT, cfg, cue, wav
sys.path.insert(0, str(ROOT/'studio'))
from backend import Studio
import basic_flow
import generation_guard
import independent_voices
import normal_voice_fallback
import repair_permissions as permissions
from review_classification import current_generic


def request(root, **changes):
    data = cfg(storage=str(root), voiceReferenceWindowRevision=independent_voices.OWN_VOICE_REVISION,
               missingVoiceRevision=permissions.MISSING_REVISION)
    data.update(changes)
    return data


class MissingVoice(unittest.TestCase):
    def test_frozen_desktop_requests(self):
        for system in ('darwin', 'win32'):
            for mode in ('basic', 'expert'):
                with self.subTest(system=system, mode=mode), tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    studio = Studio(root, ROOT/'Resources', platform=system, helper=root/'helper')
                    store = studio.store
                    store.mode = mode
                    store.settings.update(dubLanguages=['yue'], subtitleModes=['yue'])
                    video = root/'example.mkv'
                    video.write_bytes(b'fixture')
                    store.add([str(video)])
                    row = store.queue[0]
                    path = Path(store.submit(row))
                    data = path.read_bytes()
                    frozen = json.loads(data)
                    self.assertEqual(frozen['failedVoicePolicy'], 'first-take')
                    self.assertTrue(permissions.fills_missing(frozen))
                    row.update(status='paused', request=str(path))
                    store.settings['failedVoicePolicy'] = 'source'
                    self.assertEqual(Path(store.submit(row)).read_bytes(), data)

    def test_actor_retry_then_bank_only_for_missing(self):
        for mode, revision, expected in [('first-take', None, 0), ('source', permissions.MISSING_REVISION, 0),
                                        ('first-take', permissions.MISSING_REVISION, 1),
                                        ('generic', permissions.MISSING_REVISION, 1)]:
            with self.subTest(mode=mode, revision=revision), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                missing = root/'absent.wav'
                params = request(root, failedVoicePolicy=mode, missingVoiceRevision=revision)
                cues = [cue(text='開門啦。')]
                with patch('dubbing.gsv_audio', return_value=[missing]) as actor, \
                     patch('natural_schedule.prepare', return_value=[]), \
                     patch('normal_voice_fallback.repair', return_value=[missing]) as bank:
                    paths, _ = basic_flow.finish(params, root, cues, [missing], Mock(), Mock())
                    self.assertEqual(actor.call_count, 1)
                    self.assertEqual(bank.call_count, expected)
                    self.assertEqual(permissions.choose(params, root, cues, paths), ([missing], {0}))
                    if expected:
                        self.assertTrue(bank.call_args.args[0]['_mandatoryPresence'])
                        self.assertEqual(bank.call_args.args[0]['ttsBackend'], params['ttsBackend'])

    def test_no_bank_for_available_or_protected_audio(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            params = request(root, productionMode='normal', _mandatoryPresence=True)
            good = wav(root/'take.wav')
            cues = [dict(cue(), sourceClockUnconfirmed=True)]
            cues += [dict(cue(), **{key: True}) for key in ('opEdKind', 'song', 'displayOnly',
                     'preserveOriginalSpeech', 'manualRecording', 'captionOnly', 'sourcePolicyBlocked')]
            paths = [good] + [root/'absent.wav'] * (len(cues)-1)
            with patch('dubbing.profile_for') as profile, patch('dubbing.gsv_audio') as synth:
                result = normal_voice_fallback.repair(params, root, cues, paths, [dict(fit=False)]*len(cues), Mock(), Mock())
                self.assertEqual(result, paths)
                profile.assert_not_called()
                synth.assert_not_called()
            self.assertFalse(permissions.fills_missing(dict(params, editorRender=True)))

    def test_resume_after_reservation_without_audio(self):
        with tempfile.TemporaryDirectory() as d:
            for n in range(4):
                item = dict(text='出發', reviewIndex=7, profile={}, output=str(Path(d)/f'{n}.wav'))
                state = generation_guard.reserve(request(d, _generationGuardRoot=d, _mandatoryPresence=n>=2),
                                                 dict(job=d, items=[item]))
                self.assertEqual(len(state[2]), int(n < 3))
            rows = json.loads((Path(d)/'presence-call-ledger.json').read_text())
            self.assertEqual([(r['calls'], r['genericCalls']) for r in rows.values()], [(3, 1)])

    def test_report_only_for_selected_and_matching_generic(self):
        evidence = Mock()
        digest = hashlib.sha256(b'example').hexdigest()
        evidence.inspect.return_value = dict(sha256=digest)
        take = dict(selectedAudio='take.wav', selectedAudioSHA256=digest, status='selected-unverified')
        timing = dict(generationSourceAudio='take.wav')
        self.assertTrue(current_generic([take], timing, evidence))
        for key in ('skipped', 'originalPreserved', 'originalFallback'):
            self.assertFalse(current_generic([take], dict(timing, **{key: True}), evidence))
        self.assertFalse(current_generic([dict(take, status='generation-failed')], timing, evidence))
        self.assertFalse(current_generic([dict(take, selectedAudio='other.wav')], timing, evidence))
        evidence.inspect.return_value = dict(sha256='changed')
        self.assertFalse(current_generic([take], timing, evidence))


if __name__ == '__main__':
    unittest.main()
