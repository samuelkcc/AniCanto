"""Save verified desktop separation blocks and stream them into full-length tracks."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from atomic_files import write_json

RATE = 44100
BLOCK_FRAMES = 120 * RATE
CONTEXT_FRAMES = 8 * RATE
MINIMUM_FRAMES = 2 * BLOCK_FRAMES
REVISION = 'roformer-blocks-1'
TRACKS = ('background.wav', 'dialogue.wav')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_audio(path, frames):
    import soundfile as sf

    info = sf.info(path)
    if (info.frames, info.channels, info.samplerate) != (frames, 2, RATE):
        raise ValueError('Separation block has a different frame count, channel count or sample rate.')


def is_complete(block, identity):
    try:
        record = json.loads((block / 'verified.json').read_text())
        if record['identity'] != identity:
            return False
        for name in TRACKS:
            check_audio(block / name, identity['frames'])
            if digest(block / name) != record['sha256'][name]:
                return False
        return True
    except (OSError, ValueError, RuntimeError, KeyError, TypeError):
        return False


def prepare_block(source, block, identity, infer):
    import numpy as np
    import soundfile as sf

    block.mkdir(parents=True, exist_ok=True)
    first = identity['first']
    frames = identity['frames']
    start = max(0, first - CONTEXT_FRAMES)
    end = min(source.frames, first + frames + CONTEXT_FRAMES)
    with TemporaryDirectory(prefix='inference-', dir=block) as temporary:
        work = Path(temporary)
        source.seek(start)
        audio = source.read(end - start, dtype='int16', always_2d=True)
        if audio.shape != (end - start, 2):
            raise ValueError('The source audio block is incomplete.')
        sf.write(work / 'source.wav', audio, RATE, subtype='PCM_16')
        infer(work / 'source.wav', work, first, frames, source.frames)
        for name in TRACKS:
            check_audio(work / name, end - start)
            with sf.SoundFile(work / name) as track:
                track.seek(first - start)
                pcm = track.read(frames, dtype='float32', always_2d=True)
            if pcm.shape != (frames, 2) or not np.isfinite(pcm).all():
                raise ValueError('The separated audio block is incomplete or invalid.')
            part = work / (name + '.verified')
            sf.write(part, pcm, RATE, format='WAV', subtype='FLOAT')
            check_audio(part, frames)
            part.replace(block / name)
    write_json(block / 'verified.json', dict(identity=identity, sha256={name: digest(block / name) for name in TRACKS}))


def separate(source_path, out, model_sha, infer, advance):
    """Run one model across cached and incomplete blocks of the selected source."""
    import soundfile as sf

    source_sha = digest(source_path)
    blocks = []
    with sf.SoundFile(source_path) as source:
        if (source.channels, source.samplerate, source.subtype) != (2, RATE, 'PCM_16'):
            raise ValueError('Unexpected source audio format for separation blocks.')
        for first in range(0, source.frames, BLOCK_FRAMES):
            frames = min(BLOCK_FRAMES, source.frames - first)
            block = out / REVISION / str(first)
            identity = dict(sourceSHA256=source_sha, modelSHA256=model_sha, first=first, frames=frames,
                            context=CONTEXT_FRAMES)
            if not is_complete(block, identity):
                prepare_block(source, block, identity, infer)
            blocks.append(block)
            advance(first + frames, source.frames)
        container = 'RF64' if source.frames * 8 >= 2**32 - 4096 else 'WAV'
        with TemporaryDirectory(prefix='assembly-', dir=out) as temporary:
            for name in TRACKS:
                temp = Path(temporary) / name
                with sf.SoundFile(temp, 'w', RATE, 2, format=container, subtype='FLOAT') as track:
                    for block in blocks:
                        with sf.SoundFile(block / name) as part:
                            for pcm in part.blocks(blocksize=65536, dtype='float32', always_2d=True):
                                track.write(pcm)
                check_audio(temp, source.frames)
            for name in TRACKS:
                (Path(temporary) / name).replace(out / name)
    return list(TRACKS)
