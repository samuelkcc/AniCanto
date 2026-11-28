"""Recheck incomplete source PCM against bounded intervals on the frozen clock."""

import hashlib
import json
from pathlib import Path
import subprocess

from atomic_files import write_bytes, write_json

RATE = 16000
TOLERANCE = 640
WINDOW = 30 * RATE


def checked(cfg, job, raw, run):
    import numpy as np
    from source_evidence import merge_ranges
    from track_control import UserSkipped, check
    from export_retry import terminal

    expected = round(cfg['duration'] * RATE)
    if len(raw) % 4:
        raise ValueError('Decoded source PCM has an invalid sample size.')
    if len(raw) // 4 >= expected - TOLERANCE:
        return np.frombuffer(raw, dtype='<f4'), [], []

    stat = Path(cfg['video']).stat()
    start = cfg.get('startOffset', 0)
    stream = cfg.get('sourceAudioStream')
    identity = [str(Path(cfg['video']).resolve()), stat.st_size, stat.st_mtime_ns, start, cfg['duration'], stream]
    key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:20]
    folder = Path(job) / 'source-pcm-windows' / key
    folder.mkdir(parents=True, exist_ok=True)
    audio = np.zeros(expected, dtype=np.float32)
    good, unknown = [], []
    for first in range(0, expected, WINDOW):
        check(cfg)
        count = min(WINDOW, expected - first)
        interval = dict(start=first / RATE, end=(first + count) / RATE)
        marker = folder / f'{first}.json'
        pcm = folder / f'{first}.pcm'
        clip = b''
        if marker.is_file():
            try:
                record = json.loads(marker.read_text())
                if isinstance(record,dict) and record.get('status') == 'verified':
                    candidate = pcm.read_bytes()
                    if hashlib.sha256(candidate).hexdigest() == record['sha256']:
                        clip = candidate
            except (FileNotFoundError, ValueError, KeyError, TypeError):
                pass
        else:
            try:
                clip = run([cfg['ffmpeg'], '-v', 'error', '-ss', str(start + interval['start']), '-i', cfg['video'],
                            '-map', f'0:{stream}' if stream is not None else '0:a:0', '-t', str(count / RATE),
                            '-vn', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', 'pipe:1'])
            except UserSkipped:
                raise
            except (RuntimeError, ValueError, subprocess.CalledProcessError) as error:
                if terminal(error):
                    raise
                check(cfg)
                write_json(marker, dict(interval, status='unconfirmed', error=str(error)[:500]))
        if len(clip) != count * 4 or not np.isfinite(np.frombuffer(clip, dtype='<f4')).all():
            if not marker.is_file():
                write_json(marker, dict(interval, status='unconfirmed', expectedFrames=count, measuredFrames=len(clip)//4))
            unknown.append(interval)
            continue
        if not marker.is_file():
            write_bytes(pcm, clip)
            write_json(marker, dict(interval, status='verified', sha256=hashlib.sha256(clip).hexdigest()))
        audio[first:first + count] = np.frombuffer(clip, dtype='<f4')
        good.append(interval)
    write_json(Path(job) / 'source-pcm-warning.json', dict(unconfirmed=unknown))
    return audio, merge_ranges(good), unknown
