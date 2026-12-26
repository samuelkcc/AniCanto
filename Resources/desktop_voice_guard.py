"""Desktop speech evidence. Never rewrite a script or replace a saved take."""
import hashlib
import json
import math
import time
from pathlib import Path

REVISION = 'desktop-speaker-and-mix-1'


def enabled(cfg):
    return cfg.get('desktopVoiceGuard') == REVISION and not cfg.get('editorRender')


def eligible(cue):
    return cue.get('enabled', True) and not any(cue.get(k) for k in (
        'captionOnly', 'subtitleContentOnlyGap', 'preserveOriginalSpeech', 'mixedVoices',
        'opEdKind', 'sourcePolicyBlocked', 'sourceAllocationReview', 'manualRecording',
        'nonverbal', 'vocalization', 'displayOnly', 'protectedAudio', 'song', 'editorAudio'))


def actor(cue):
    value = cue.get('speakerId')
    return None if str(value).startswith('line-') else value


def sustained(path):
    """Reject broken PCM and isolated impulses. Keep brief, low-level replies."""
    import wave
    import numpy as np
    try:
        with wave.open(str(path),'rb') as f:
            if f.getsampwidth()!=2 or not f.getnframes():
                return False
            frames=f.getnframes()
            channels=f.getnchannels()
            rate=f.getframerate()
            x=np.frombuffer(f.readframes(frames),dtype='<i2')
            if len(x)!=frames*channels:
                return False
            x=np.max(np.abs(x.reshape(frames,channels).astype('int32')),axis=1)
            step=max(1,round(rate*.01))
            # At least 30 ms of activity, not necessarily contiguous. An
            # isolated click or a small DC offset cannot satisfy this test.
            x=x[:frames//step*step].reshape(-1,step)
            return bool(np.count_nonzero((np.ptp(x,axis=1)>32) &
                        ((x>32).sum(axis=1)>=max(1,step//12)))>=3)
    except (OSError, EOFError, wave.Error, ValueError):
        return False


def screen_takes(cfg,job,cues,paths):
    """Leave the original file intact and send only failed dialogue to bounded fill."""
    from normal_mode import audio_present
    from dubbing import is_vocalization
    from atomic_files import write_json
    selected=list(paths)
    if not enabled(cfg):
        return selected
    rows=[]
    for i,(cue,path) in enumerate(zip(cues,paths)):
        if (not eligible(cue) or is_vocalization(cue) or not cue.get('cantonese','').strip()
                or not audio_present(path) or sustained(path)):
            continue
        index=cue.get('reviewIndex',i)+1
        selected[i]=Path(job)/f'skipped-no-sustained-signal-{index}.wav'
        rows.append(dict(index=index,originalAudio=str(path),reason='no-sustained-signal'))
    write_json(Path(job)/'desktop-take-check.json',dict(revision=REVISION,rows=rows))
    return selected


def match(entries):
    """Choose one clean anchor. Require direct evidence for every member, never chaining."""
    import numpy as np
    anchors = sorted((r for r in entries if r['clean']), key=lambda r: (-r['rank'], r['i']))
    if not anchors:
        return []
    vectors = np.stack([r['vector'] for r in anchors])
    matches = []
    positions = {r['i']:j for j,r in enumerate(anchors)}
    mapped = set()
    for row in sorted(entries, key=lambda r: (-r['rank'],r['i'])):
        scores = vectors @ row['vector']
        own = positions.get(row['i'])
        if own is not None:
            scores[own] = -1
        best = int(scores.argmax())
        # A weak or absent own reference needs stronger identity evidence.
        threshold = .76 if row['missing'] else .65 if own is not None else .70
        if scores[best] < threshold:
            continue
        close = np.flatnonzero(scores >= scores[best] - .10)
        if np.any(vectors[close] @ vectors[best] < .60):
            continue
        similar = np.flatnonzero(scores >= max(threshold, scores[best] - .10))
        pick = int(similar[0])
        chosen = anchors[pick]
        if (own is not None and pick >= own) or chosen['i'] in mapped:
            continue
        # Require a unique reciprocal match on less distinctive voices.
        if scores[pick] < .75 and own is not None:
            reverse = vectors @ chosen['vector']
            reverse[[own,pick]] = -1
            if len(close) != 1 or reverse.max() > scores[pick] - .10:
                continue
        if row.get('actor') and chosen.get('actor') and row['actor'] != chosen['actor']:
            continue
        if any(float(v @ chosen['vector']) < (.68 if row['missing'] else .57)
               for v in row['parts']):
            continue
        mapped.add(row['i'])
        matches.append(dict(index=row['i'], donor=chosen['i'], missing=row['missing'],
                            similarity=round(float(scores[similar[0]]), 4)))
    return matches


def analyze(cfg, profiles):
    """Run inside the existing isolated separation runtime. Keep embeddings in memory."""
    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio
    import onnxruntime as ort
    from reference_quality import measure
    from independent_voices import confirmed_source_range
    from speakers import speaker_vector
    from onnx_accel import session
    started = time.monotonic()
    root = Path(cfg['storage'])
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    torch.set_num_threads(4)
    model = session(root/'models/speakers/voxceleb_resnet34_LM.onnx', options, root, 'speaker-mapping')
    entries = []
    calls = 0
    bounded = False
    with sf.SoundFile(cfg['audio']) as audio:
        sr = audio.samplerate
        for profile in profiles:
            if time.monotonic() - started >= 120 or calls >= 1536:
                bounded = True
                break
            i = profile['sourceIndex']
            cue = cfg['cues'][i]
            if not eligible(cue):
                continue
            span = confirmed_source_range(cue)
            missing = not profile.get('reference')
            # A display interval can supply an identity probe only. It cannot
            # become a voice reference, a speech clock, or proof of dialogue.
            if not span and missing:
                if any(c is not cue and c.get('enabled', True) and not c.get('captionOnly')
                       and c['start'] < cue['end'] and c['end'] > cue['start'] for c in cfg['cues']):
                    continue
                span = (cue['start'], cue['end'])
            if not span:
                continue
            a, b = span
            if not (0 <= a < b <= audio.frames/sr and (.0 < b-a <= 12)):
                continue
            if b-a < (1.6 if missing else .75):
                continue
            audio.seek(round(a*sr))
            x = audio.read(round(b*sr)-round(a*sr), dtype='float32', always_2d=True).mean(axis=1)
            quality = measure(x, sr)
            if quality['score'] < 56 or quality.get('activeRMSDB', -100) < -46 or quality['clippedFraction'] > .005:
                continue
            if sr != 16000:
                x = torchaudio.functional.resample(torch.from_numpy(x), sr, 16000).numpy()
            # Keep all phonemes for the main embedding. Check both ends separately.
            # Unconfirmed probes require independent, non-overlapping halves.
            count = 3 if len(x) >= 24000 else 1
            if calls + count > 1536:
                bounded = True
                break
            vec = speaker_vector(model, x)
            parts = [vec]
            if count == 3:
                width = int(len(x) * (.50 if missing else .75))
                parts = [speaker_vector(model, x[:width]), speaker_vector(model, x[-width:])]
            calls += count
            if min(float(v @ vec) for v in parts) < .65 or parts[0] @ parts[-1] < .55:
                continue
            owned = profile.get('referenceRanges') or []
            aligned = len(owned)==1 and a-.25 <= owned[0][0] <= a+.011 and b-.011 <= owned[0][1] <= b+.25
            clean = bool(not missing and aligned and b-a >= 1.5 and not quality['warnings']
                         and profile.get('referenceSHA256'))
            entries.append(dict(i=i, vector=vec, parts=parts, missing=missing, clean=clean,
                                actor=actor(cue),
                                rank=quality['score'] + min(4, b-a)*5))
    return dict(matches=match(entries), modelCalls=calls, seconds=round(time.monotonic()-started, 3),
                inspected=len(entries), status='bounded' if bounded else 'checked')


def bind(saved, cues):
    """Bind the donor transcript and WAV as a pair, retaining each line's own identity."""
    profiles = {p['sourceIndex']:p for p in saved['profiles']}
    assignments = {r['index']:r for r in saved['assignments']}
    selected = {}
    for item in saved.get('speakerCheck', {}).get('matches', []):
        i, donor = item['index'], item['donor']
        other = profiles[donor]
        if not (eligible(cues[i]) and eligible(cues[donor]) and other.get('reference')
                and other.get('promptText','').strip() and not other.get('referenceIssue')
                and not other.get('mixedReference') and not other.get('engineReferences')
                and other.get('language') == profiles[i].get('language')):
            continue
        ref = Path(other['reference'])
        if not ref.is_file() or hashlib.sha256(ref.read_bytes()).hexdigest()!=other.get('referenceSHA256'):
            continue
        chosen = dict(other, id=profiles[i]['id'], name=profiles[i]['name'],
                      sharedReferenceIndex=donor, sourceIndex=i, identityStatus='acoustic-match')
        selected[i] = chosen
        assignments[i].update(identityEvidence=dict(state='acoustic-match', **item),
                              speakerNote='使用同聲紋嘅清晰原聲參考，保留本句對白同時間。')
    # Apply together so a donor cannot be replaced by a donor of its own.
    saved['profiles'] = [selected.get(p['sourceIndex'], p) for p in saved['profiles']]
    saved['speakerCheck']['shared'] = len(selected)


def compare_take(dry, mixed):
    """Estimate foreground against residual on active samples. Not a language verdict."""
    import numpy as np
    n = min(len(dry), len(mixed))
    if n < 320 or n < .95*len(dry):
        return dict(reason='short-mix')
    x, y = dry[:n].astype('float64'), mixed[:n].astype('float64')
    active = abs(x) > max(32, .05 * np.max(abs(x)))
    if active.sum() < 160:
        return dict(reason='quiet-take')
    x, y = x[active], y[active]
    gain = float((x @ y) / (x @ x))
    rms = lambda z: float(np.sqrt(np.mean(z*z)))
    db = lambda z: round(20*math.log10(max(z, .001)/32768), 2)
    dry_db = db(rms(x))
    voice_db = db(max(0.,gain)*rms(x))
    margin = round(voice_db - db(rms(y - gain*x)), 2)
    reason = ('quiet-take' if dry_db < -38 else 'weak-mix' if voice_db < -38 or
              voice_db < dry_db - 12 or margin < -3 else '')
    return dict(dryDB=dry_db, estimatedVoiceDB=voice_db, marginDB=margin, reason=reason)


def inspect_track(w, cfg, track):
    import tempfile
    import wave
    import numpy as np
    from audio_fallback import read_json
    from track_control import check, UserSkipped
    from speechcheck import inspect
    folder = Path(track['folder'])
    review = read_json(folder/'review.json', {})
    cues = {c.get('reviewIndex', i)+1:c for i,c in enumerate(review.get('cues', []))}
    replaced = {r['index'] for r in track['report'].get('audioFallbacks', [])}
    rows = [r for r in read_json(folder/'timing.json', []) if r.get('index') in cues
            and r['index'] not in replaced and eligible(cues[r['index']])
            and not any(r.get(k) for k in ('skipped','originalPreserved','originalFallback'))
            and r.get('renderedAudio') and cues[r['index']].get('cantonese','').strip()]
    result = dict(status='checked', rows=[], revision=REVISION, asrCalls=0, issues=[])
    if not rows:
        return dict(result, status='no-eligible-takes')
    start = time.monotonic()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        with wave.open(str(rows[0]['renderedAudio']), 'rb') as f:
            sr = f.getframerate()
        decoded = Path(tmp)/'mix.wav'
        w.run([cfg['ffmpeg'],'-v','error','-xerror','-i',track['output'],'-map','0:a:0',
               '-ar',str(sr),'-ac','1','-c:a','pcm_s16le',decoded])
        with wave.open(str(decoded),'rb') as mix:
            for row in rows:
                check(cfg)
                with wave.open(str(row['renderedAudio']),'rb') as f:
                    if (f.getsampwidth(),f.getnchannels(),f.getframerate()) != (2,1,sr):
                        raise ValueError('Unexpected rendered take format')
                    raw = np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
                mix.setpos(min(mix.getnframes(),max(0,round(row['renderedStart']*sr))))
                mixed = np.frombuffer(mix.readframes(len(raw)),dtype='<i2')
                evidence = compare_take(raw,mixed)
                evidence.update(index=row['index'], start=row['renderedStart'])
                result['rows'].append(evidence)
    result['mixSeconds'] = round(time.monotonic()-start, 3)
    if track['language']=='yue':
        if not (Path(cfg.get('storage',''))/'asr-ready.json').is_file():
            result['status']='asr-unavailable'
        else:
            started = time.monotonic()
            try:
                # Use the selected local recognizer. Reserve each audio/script pair once.
                checks=inspect(dict(cfg,targetLanguage='yue',_advisoryStats=result),
                               folder,[cues[r['index']] for r in rows],
                               [r['renderedAudio'] for r in rows],w.emit)
                for row, verdict in zip(result['rows'], checks, strict=True):
                    row['asr']=verdict
                    if not verdict.get('deferred') and verdict.get('requiresReview') and (verdict.get('criticalDifferences')
                            or verdict.get('languageMismatch') or verdict.get('languageUnverified')
                            or verdict.get('similarity',0) < .73):
                        row['asrAdvisory']=True
            except UserSkipped:
                raise
            except (ValueError,RuntimeError,OSError,KeyError) as exc:
                result.update(status='asr-unavailable', error=str(exc)[:300])
            result['asrSeconds']=round(time.monotonic()-started,3)
    result['issues']=[r['index'] for r in result['rows'] if r['reason'] or r.get('asrAdvisory')]
    return result


def review_tracks(w, cfg, tracks, target_keys):
    from track_control import UserSkipped
    if not enabled(cfg):
        return []
    summaries=[]
    for track in tracks:
        if target_keys is not None and track['engine']+':'+track['language'] not in target_keys:
            continue
        try:
            report=inspect_track(w,cfg,track)
        except UserSkipped:
            raise
        except (OSError, ValueError, RuntimeError, KeyError, ImportError, TypeError, EOFError, __import__('wave').Error) as exc:
            report=dict(revision=REVISION,status='unavailable',error=str(exc)[:300],rows=[],issues=[])
        w.atomic_json(Path(track['folder'])/'desktop-listening.json',report)
        summaries.append(dict(engine=track['engine'],language=track['language'],
                              **{k:v for k,v in report.items() if k!='rows'}))
    return summaries
