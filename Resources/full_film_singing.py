"""Cache bounded desktop song analysis and apply it to the frozen audio clock."""

import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import time

from atomic_files import write_json

WINDOW_SECONDS = 120
REVISION = 'desktop-whole-film-singing-1'
SCORE_KEYS = ('start', 'duration', 'speech', 'singing', 'choir_singing')


def valid(rows, length):
    return isinstance(rows, list) and rows and all(
        isinstance(row, dict) and all(type(row.get(key)) in (int, float) and math.isfinite(row[key]) for key in SCORE_KEYS)
        and 0 <= row['start'] < length and row['duration'] > 0 and row['start'] + row['duration'] <= length + .1
        and all(0 <= row[key] <= 1 for key in SCORE_KEYS[2:])
        for row in rows)


def ranges(rows, duration):
    """Require positive singing evidence and protect coincident spoken dialogue."""
    rows = sorted(rows, key=lambda row: row['start'])
    centers = [row['start'] + row['duration'] / 2 for row in rows]
    songs, mixed = [], []
    for result, simultaneous, minimum in ((songs, False, 6), (mixed, True, 3)):
        pending = []

        def finish():
            if len(pending) >= 2 and any(item[2] for item in pending) and pending[-1][1] - pending[0][0] >= minimum:
                result.append(dict(start=pending[0][0], end=pending[-1][1]))
            pending.clear()

        for i, row in enumerate(rows):
            a, b = row['start'], row['start'] + row['duration']
            adjacent = rows[max(i - 1, 0):i] + rows[i + 1:i + 2]
            speech_overlap = any(r['speech'] >= .25 and r['start'] < b and r['start'] + r['duration'] > a for r in adjacent)
            singing = max(row['singing'], row['choir_singing'])
            speech = row['speech']
            if i:
                a = max(a, (centers[i - 1] + centers[i]) / 2)
            if i + 1 < len(rows):
                b = min(b, (centers[i] + centers[i + 1]) / 2)
            b = min(duration, b)
            eligible = (speech >= .35) if simultaneous else (speech < .25 and not speech_overlap)
            if singing < .4 or not eligible or b <= a:
                finish()
                continue
            if pending and a > pending[-1][1] + .001:
                finish()
            pending.append((a, b, singing >= .55 and (not simultaneous or speech >= .45)))
        finish()
    return songs, mixed


def prepare(cfg, job, run, emit):
    if cfg.get('fullFilmSinging') is not True:
        return
    from export_retry import terminal
    from track_control import UserSkipped, check

    video = Path(cfg['video'])
    stat = video.stat()
    start, duration = cfg.get('startOffset', 0), cfg['duration']
    stream = cfg.get('sourceAudioStream')
    scope = [str(video.resolve()), stat.st_size, stat.st_mtime_ns, start, duration, stream, REVISION]
    folder = Path(job) / REVISION
    folder.mkdir(exist_ok=True)
    rows = []
    unavailable = calls = 0
    seconds = 0.0
    for index in range(math.ceil(duration / WINDOW_SECONDS)):
        check(cfg)
        offset = index * WINDOW_SECONDS
        length = min(WINDOW_SECONDS, duration - offset)
        marker = folder / f'{index}.json'
        record = {}
        if marker.is_file():
            try:
                record = json.loads(marker.read_text())
            except ValueError:
                pass
        else:
            with TemporaryDirectory(prefix='audio-', dir=folder) as temporary:
                audio = Path(temporary) / 'source.wav'
                try:
                    run([cfg['ffmpeg'], '-v', 'error', '-y', '-ss', str(start + offset), '-i', video,
                         '-map', f'0:{stream}' if stream is not None else '0:a:0', '-t', str(length),
                         '-vn', '-ac', '1', '-ar', '16000', audio])
                    check(cfg)
                    write_json(marker, dict(scope=scope, status='reserved'))
                    began = time.monotonic()
                    calls += 1
                    try:
                        scores = json.loads(run([cfg['executable'], '--classify-opening', audio]))
                    finally:
                        seconds += time.monotonic() - began
                    if not valid(scores, length):
                        raise ValueError('Incomplete singing classification.')
                    record = dict(scope=scope, status='complete', scores=scores)
                    write_json(marker, record)
                except UserSkipped:
                    raise
                except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
                    if terminal(error):
                        raise
                    check(cfg)
                    write_json(marker, dict(scope=scope, status='unavailable', error=str(error)[:500]))
        scores = record.get('scores') if isinstance(record, dict) and record.get('scope') == scope else None
        if not valid(scores, length):
            unavailable += 1
            continue
        rows.extend(dict(row, start=offset + row['start'], duration=min(row['duration'], length - row['start'])) for row in scores)
    songs, mixed = ranges(rows, duration)
    cfg['_fullFilmSongs'] = songs
    cfg['_fullFilmMixed'] = mixed
    write_json(Path(job) / 'full-film-singing.json', dict(songs=songs, mixed=mixed, unavailableWindows=unavailable,
               newClassifierCalls=calls, newClassifierSeconds=round(seconds, 3)))
    emit('Song analysis', 'Whole-film singing analysis completed. See the review report for confirmed and unavailable ranges.')


def apply(cfg, cues, job):
    """Keep crossing captions intact and retain the source text of confirmed songs."""
    if not cfg.get('_fullFilmSongs'):
        return
    from source_evidence import caption_records
    captions = caption_records(job)
    bounds = cues + captions
    for song in cfg.get('_fullFilmSongs', []):
        a, b = song['start'], song['end']
        while True:
            left = max([a] + [c['end'] for c in bounds if c['start'] < a - .001 < c['end'] - .002])
            right = min([b] + [c['start'] for c in bounds if c['start'] + .002 < b + .001 < c['end']])
            if (left, right) == (a, b) or right <= left:
                break
            a, b = left, right
        song.update(start=left, end=right)
        if right - left < 6:
            continue
        for cue in cues:
            if left <= cue['start'] and cue['end'] <= right:
                cue['preserveOriginalSpeech'] = True
                cue['originalSpeechReason'] = 'confirmed-source-song'
                matching = [row['text'] for row in captions if cue['start'] <= row['start'] and row['end'] <= cue['end']]
                cue['originalSongCaption'] = '\n'.join(matching) or cue.get('text') or cue.get('japanese') or ''
    cfg['_fullFilmSongs'] = [song for song in cfg.get('_fullFilmSongs', []) if song['end'] - song['start'] >= 6]
    report_path = Path(job) / 'full-film-singing.json'
    if report_path.is_file():
        report = json.loads(report_path.read_text())
        report['songs'] = cfg['_fullFilmSongs']
        write_json(report_path,report)


def mix_background(cfg, job, background, cues, run):
    """Use one background source where singing and rendered dialogue coincide."""
    if not cfg.get('_fullFilmMixed'):
        return background
    timing = Path(job) / 'timing.json'
    if not timing.is_file():
        return background
    from source_evidence import merge_ranges

    delivered = {row['index']: row for row in json.loads(timing.read_text())
                 if row.get('renderedSeconds', 0) > 0 and not row.get('skipped') and not row.get('originalPreserved')}
    spans = []
    for index, cue in enumerate(cues):
        row = delivered.get(cue.get('reviewIndex', index) + 1)
        if not row or cue.get('preserveOriginalSpeech'):
            continue
        start = max(cue.get('speechStart', cue['start']), row['renderedStart'])
        end = min(cue.get('speechEnd', cue['end']), row['renderedEnd'])
        for region in cfg['_fullFilmMixed']:
            a, b = max(start, region['start']), min(end, region['end'])
            if b > a:
                spans.append(dict(start=a, end=b))
    spans = merge_ranges(spans)
    if not spans:
        return background
    from nonverbal import preserve_background
    ranges = [(span['start'],span['end']) for span in spans]
    work = Path(job) / 'singing-background'
    work.mkdir(exist_ok=True)
    try:
        return preserve_background(dict(cfg,_originalSoundRanges=ranges),work,background,run,lambda *_:None)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        from final_background445 import mandatory
        from export_retry import terminal
        mandatory(error,cfg)
        if terminal(error):
            raise
        write_json(Path(job) / 'singing-background-warning.json', dict(error=str(error)[:500], ranges=spans))
        return background
