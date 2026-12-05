"""Recheck incomplete source PCM against bounded intervals on the frozen clock."""

import hashlib
import json
from pathlib import Path
import subprocess

from atomic_files import write_bytes, write_json

RATE = 16000
TOLERANCE = 640
WINDOW = 30 * RATE
REVISION = 'bounded-decode-v2'
TAIL_TOLERANCE = RATE // 10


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
    identity = [REVISION, str(Path(cfg['video']).resolve()), stat.st_size, stat.st_mtime_ns, start, cfg['duration'], stream]
    key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:20]
    folder = Path(job) / 'source-pcm-windows' / key
    folder.mkdir(parents=True, exist_ok=True)
    audio = np.zeros(expected, dtype=np.float32)
    good, unknown = [], []
    for first in range(0, expected, WINDOW):
        check(cfg)
        count = min(WINDOW, expected - first)
        final = first + count == expected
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
                # A seek can change the number of resampled frames at packet boundaries.
                # Decode a small guard interval and keep only the requested frame range.
                read_frames = count if final else count + TOLERANCE
                clip = run([cfg['ffmpeg'], '-v', 'error', '-ss', str(start + interval['start']), '-i', cfg['video'],
                            '-map', f'0:{stream}' if stream is not None else '0:a:0', '-t', str(read_frames / RATE),
                            '-xerror', '-vn', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', 'pipe:1'])
            except UserSkipped:
                raise
            except (RuntimeError, ValueError, subprocess.CalledProcessError) as error:
                if terminal(error):
                    raise
                check(cfg)
                write_json(marker, dict(interval, status='unconfirmed', error=str(error)[:500]))
        frames = min(len(clip) // 4, count)
        # Keep the decoded part of a short audio tail. Its missing interval
        # still enters recognition as unknown.
        tail_prefix = final and 0 < frames < count and count - frames <= TAIL_TOLERANCE
        if len(clip) % 4 or (frames != count and not tail_prefix) or not np.isfinite(np.frombuffer(clip, dtype='<f4')).all():
            if not marker.is_file():
                write_json(marker, dict(interval, status='unconfirmed', expectedFrames=count, measuredFrames=len(clip)//4))
            unknown.append(interval)
            continue
        if not marker.is_file():
            clip = clip[:frames * 4]
            write_bytes(pcm, clip)
            write_json(marker, dict(interval, status='verified', sha256=hashlib.sha256(clip).hexdigest()))
        audio[first:first + frames] = np.frombuffer(clip, dtype='<f4', count=frames)
        decoded_end = (first + frames) / RATE
        good.append(dict(start=interval['start'], end=decoded_end))
        if tail_prefix:
            unknown.append(dict(start=decoded_end, end=interval['end']))
    write_json(Path(job) / 'source-pcm-warning.json', dict(unconfirmed=unknown))
    return audio, merge_ranges(good), unknown
