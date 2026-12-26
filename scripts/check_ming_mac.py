"""Compare isolated Mac takes with HK ASR. Keep the transcript advisory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'Resources'))
from speechcheck import MAX_ADVISORY_CALLS, similarity, text_key, critical_omissions
from atomic_files import write_json


def digest(path):
    with path.open('rb') as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
        return h.hexdigest()


def compare(script, heard):
    return dict(expected=script, heard=heard, similarity=round(similarity(script,heard),4),
                differences=critical_omissions(script,heard),
                checkByEar=not text_key(script) or text_key(script)!=text_key(heard))


def main(job, weights):
    job = job.resolve(strict=True)
    job.relative_to(ROOT/'temp')
    if sys.platform!='darwin':
        raise ValueError('Use the Mac preview.')
    inventory = json.loads((ROOT/'docs/DESKTOP-459-HK-ASR-950.json').read_text())
    revision = inventory['revision']
    if revision!='27dac925bec3362e13344b7cdbd90850835eb018' or len(inventory['files'])!=15:
        raise ValueError('Check the HK ASR inventory.')
    for entry in inventory['files']:
        p = weights/entry['file']
        if p.stat().st_size!=entry['bytes'] or digest(p)!=entry['sha256']:
            raise ValueError(f'Check {p.name}.')
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    from mlx_audio.stt import load
    import mlx.core as mx
    import numpy as np
    start = time.monotonic()
    cache = job/'hk-advisory'
    cache.mkdir(exist_ok=True)
    model = None
    calls = 0
    rows = []
    for row in json.loads((job/'timing.json').read_text()):
        out = dict(index=row['index'], start=row['start'], state='unverified')
        rows.append(out)
        if any(row.get(k) for k in ('originalFallback','originalPreserved','skipped')):
            out['state']='excluded'
            continue
        if not row.get('renderedAudio') or not row.get('text'):
            continue
        wav = Path(row['renderedAudio']).resolve(strict=True)
        wav.relative_to(job)
        key = digest(wav)
        result = cache/(key+'.json')
        reserve = cache/(key+'.reserved')
        if not result.exists() and not reserve.exists() and len(list(cache.glob('*.reserved')))<MAX_ADVISORY_CALLS:
            pcm = subprocess.check_output(['ffmpeg','-v','error','-i',wav,'-ac','1','-ar','16000','-f','f32le','-'])
            if model is None:
                model = load(str(weights.resolve()))
            with reserve.open('x') as file:
                file.write(revision)
            t = time.monotonic()
            calls += 1
            transcript = model.generate(np.frombuffer(pcm,np.float32).copy(),max_tokens=54,verbose=False)
            write_json(result, dict(revision=revision, heard=transcript.text, seconds=time.monotonic()-t))
        if result.is_file():
            saved = json.loads(result.read_text())
            if saved['revision']==revision:
                out.update(state='advisory', audioSHA256=key, **compare(row['text'],saved['heard']))
    summary = dict(revision=revision, total=len(rows), calls=calls, seconds=time.monotonic()-start,
                   peakMLXBytes=mx.get_peak_memory(), differences=sum(r.get('checkByEar',False) for r in rows),
                   excluded=sum(r['state']=='excluded' for r in rows),
                   unknown=sum(r['state']=='unverified' for r in rows))
    write_json(cache/'report.json', dict(summary, rows=rows))
    print(summary)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job',type=Path)
    parser.add_argument('weights',type=Path)
    main(**vars(parser.parse_args()))
