"""Mix verified original sound windows with fixed memory and filter size."""

from fractions import Fraction
import json
from pathlib import Path

from audio_format import delivery_rate


def audio_frames(cfg, path, run, rate):
    probe = cfg.get('ffprobe') or Path(cfg['ffmpeg']).with_name(
        'ffprobe' + Path(cfg['ffmpeg']).suffix)
    streams = json.loads(run([probe, '-v', 'error', '-select_streams', 'a:0',
                              '-show_entries', 'stream=duration_ts,time_base,sample_rate,channels',
                              '-of', 'json', path])).get('streams', [])
    if not streams or not streams[0].get('duration_ts'):
        raise ValueError('The audio track has no verified sample count.')
    audio = streams[0]
    frames = round(int(audio['duration_ts']) * Fraction(audio['time_base']) * rate)
    if frames <= 0:
        raise ValueError('The audio track is empty.')
    return frames, int(audio['sample_rate']), int(audio['channels'])


def write_mask(path, events, rate, total, check):
    import numpy as np

    with path.open('wb') as stream:
        end = 0
        for event in events:
            first = round(event['start'] * rate)
            last = min(total, round(event['end'] * rate))
            duration = event['end'] - event['start']
            end = max(end, last)
            stream.seek(first * 2)
            for offset in range(first, last, rate):
                check()
                clock = np.arange(offset - first, min(last, offset + rate) - first) / rate
                fade_in = np.minimum(1, clock / .015)
                fade_out = np.clip(1 - (clock - max(0, duration - .025)) / .025, 0, 1)
                gain = fade_in * fade_out * event['gain']
                stream.write(np.rint(gain * 32767).astype('<i2').tobytes())
        stream.truncate(end * 2)
    return end


def mix(cfg, job, voice, events, run, emit):
    from media_progress import run as run_progress
    from track_control import check

    rate = delivery_rate(cfg)
    total, _, _ = audio_frames(cfg, voice, run, rate)
    output = job / 'cantonese-performance.wav'
    partial = job / 'cantonese-performance.partial.wav'
    mask = job / 'performance-gain.partial.pcm'
    progress = job / 'performance-mix.progress'
    try:
        end = write_mask(mask, events, rate, total, lambda: check(cfg))
        if not end:
            raise ValueError('The performance windows do not cover any audio samples.')
        source_frames, _, _ = audio_frames(cfg, cfg['dialoguePath'], run, rate)
        if source_frames < end:
            raise ValueError('The separated source audio ends before a selected performance window.')
        mono = f'aresample={rate},aformat=sample_fmts=flt:channel_layouts=mono'
        graph = (f'[0:a]{mono},asetpts=PTS-STARTPTS[voice];'
                 f'[1:a]{mono},asetpts=PTS-STARTPTS[source];'
                 '[2:a]volume=32768/32767,apad[mask];[source][mask]amultiply[events];'
                 '[voice][events]amix=inputs=2:duration=first:normalize=0,'
                 'alimiter=limit=0.95:level=0:latency=1[out]')
        def report(seconds):
            fraction = min(.99, seconds * rate / total)
            emit('原聲表演混音', f'{fraction:.0%}', .92,
                 voiceMixFraction=fraction)

        run_progress([cfg['ffmpeg'], '-v', 'error', '-xerror', '-y', '-i', voice,
                      '-i', cfg['dialoguePath'], '-f', 's16le', '-ar', str(rate), '-ac', '1',
                      '-i', mask, '-filter_complex', graph, '-map', '[out]', '-ar', str(rate),
                      '-ac', '1', '-c:a', 'pcm_s16le', '-rf64', 'auto', partial],
                     progress, report, lambda: check(cfg))
        if audio_frames(cfg, partial, run, rate) != (total, rate, 1):
            raise ValueError('The restored audio does not cover the verified dubbing timeline.')
        partial.replace(output)
        return output
    finally:
        partial.unlink(missing_ok=True)
        mask.unlink(missing_ok=True)
