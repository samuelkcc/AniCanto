"""Optional, local Cantonese take review. No source recognition or synthesis."""
import hashlib
import json
import os
import subprocess
import sys
import time
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from atomic_files import write_json

REVISION = 'hk-rendered-464'
LIMIT = 24
SECONDS = 60


def model(platform):
    return 'hk-asr-native' if platform == 'win32' else 'hk-asr-mlx8'


def enabled(settings):
    return settings.get('hkReadback', True) is True and 'yue' in settings.get('dubLanguages', [])


def deployment(requested, settings, platform):
    return dict(requested, hkReadback=model(platform)) if enabled(settings) else dict(requested)


def freeze(settings):
    if enabled(settings):
        settings.update(hkReadbackRevision=REVISION, hkReadbackModel=model(sys.platform),
                        hkReadbackLimit=LIMIT, hkReadbackSeconds=SECONDS)


def compare(script, heard):
    def clean(value):
        return ''.join(c for c in unicodedata.normalize('NFKC', value).casefold() if c.isalnum()).replace('啊','呀')
    a, b = clean(script), clean(heard)
    if not a or not b:
        return 'undecided'
    score = SequenceMatcher(None, a, b, autojunk=False).ratio()
    if score >= .72:
        return 'similar'
    return 'review' if len(a) >= 4 and score < .40 else 'undecided'


def _listen(cfg, job, items, cache, seconds):
    from runtime_paths import python_for
    from track_control import check
    python = python_for(cfg['storage'], 'asr-runtime')
    request = job / 'hk-listen.json'
    # Neither input text nor previous recognition is supplied to the ASR.
    write_json(request, dict(storage=str(cfg['storage']), ffmpeg=str(cfg['ffmpeg']),
                             items=items, cache=str(cache), asrModel=cfg['hkReadbackModel']))
    script = Path(__file__).with_name('normal_mode.py')
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', PYTHONUTF8='1')
    if sys.platform == 'win32':
        env['PYTHONPATH'] = os.pathsep.join([str(script.parent.parent), env.get('PYTHONPATH','')])
    end = time.monotonic() + seconds
    with (job/'hk-listen.log').open('w') as log:
        proc = subprocess.Popen([str(python), str(script), 'normal-listen', str(request)],
                                stdout=log, stderr=subprocess.STDOUT, env=env)
        try:
            while proc.poll() is None:
                check(cfg)
                if time.monotonic() >= end:
                    return 'timeout'
                time.sleep(.15)
            return 'complete' if proc.returncode == 0 else 'unavailable'
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def review(cfg, job, rows, warnings, emit):
    if (cfg.get('hkReadbackRevision') != REVISION or cfg.get('targetLanguage') != 'yue'
            or cfg.get('hkReadbackModel') != model(sys.platform) or not cfg.get('hkReadback', True)
            or cfg.get('editorRender') or cfg.get('manualRetake')):
        return
    try:
        _review(cfg, Path(job), rows, warnings, emit)
    except (OSError, ValueError) as exc:
        emit('廣東話回聽', '回聽未完成，保留配音。'+str(exc))


def _review(cfg, job, rows, warnings, emit):
    from model_catalog import resolve, choice
    from repair_limits import remaining
    ident = cfg['hkReadbackModel']
    limit = min(LIMIT, int(cfg['hkReadbackLimit']))
    seconds = min(SECONDS, float(cfg['hkReadbackSeconds']))
    if remaining() is not None:
        seconds = min(seconds, remaining())
    if seconds <= 0 or limit <= 0:
        return
    items = {}
    revision = choice(ident)['revision']
    for row in rows:
        if (row.get('skipped') or row.get('originalPreserved') or row.get('manualRecording')
                or not row.get('text') or not row.get('renderedAudio') or not .25 <= row.get('renderedSeconds',0) <= 25):
            continue
        path = Path(row['renderedAudio'])
        if not path.is_file() or path.stat().st_size <= 44:
            continue
        key = hashlib.sha256((REVISION+revision).encode()+path.read_bytes()).hexdigest()
        items.setdefault(key, []).append(row)
        if len(items) >= limit:
            break
    if not items:
        return
    cache = job/'hk-listen-result.json'
    reservation = job/'hk-listen-reservation.json'
    if not reservation.exists():
        try:
            resolve(cfg['storage'], ident)
        except ValueError:
            emit('廣東話回聽','未安裝香港廣東話回聽模型，保留原有配音。')
            return
        # Exclusive reservation survives a crash before the first result.
        with reservation.open('x') as f:
            json.dump(dict(revision=REVISION,model=ident,seconds=seconds,keys=list(items)),f)
        emit('廣東話回聽',f'核對 {len(items)} 段廣東話配音。')
        start = time.monotonic()
        status = _listen(cfg, job, [dict(key=k,audio=v[0]['renderedAudio']) for k,v in items.items()],cache,seconds)
        write_json(job/'hk-listen-cost.json',dict(status=status,seconds=time.monotonic()-start,
                                                requested=len(items),model=ident,revision=revision))
    saved = json.loads(cache.read_text()) if cache.exists() else {}
    for key, group in items.items():
        heard = saved.get(key,{}).get('heard','')
        for row in group:
            result = compare(row['text'],heard)
            row['hkReadback'] = dict(result=result,heard=heard,model=ident,revision=revision)
            if result == 'review':
                row['needsReview'] = True
                warnings.append(dict(index=row['index'],kind='hk-readback-review',
                                     message='廣東話回聽同譯稿有出入，請試聽。原有錄音已保留。'))
