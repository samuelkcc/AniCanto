"""Ming 3.0. Keep each saved job on its pinned production adapter."""
import contextlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time

MODEL = 'ming3-0.5b-8bit'
PIN = 'd0d1da6f627e4b3f20cc2db6ba4aee86d45343ad'
REVISION = f'{MODEL}-{PIN}-mlx-audio-0.6.13-yue-2'
RATE = 44100


if sys.platform=='win32':
    from ming_native import MODEL, PIN, REVISION


def install(root, variant=None):
    from dubbing_setup import call, download, emit
    from runtime_paths import python_for, packages_ready
    from voice_models import install_files, mark_ready
    from atomic_files import write_json
    if sys.platform!='darwin' or variant not in (None,MODEL):
        raise ValueError('Unsupported Ming setup.')
    if not packages_ready(root,'ming3-runtime'):
        from mac_runtime import ensure
        ensure(root,'ming3-runtime')
    row, weights = install_files(root,'ming3',MODEL,download,emit)
    python=python_for(root,'ming3-runtime')
    call([python,Path(__file__), 'probe',weights])
    mark_ready(root,row)
    write_json(root/'ming3-ready.json',dict(model=MODEL,variant=MODEL,revision=PIN,modelLoadPassed=True))


def validate(cfg):
    if cfg.get('targetLanguage') not in ('yue','zh','en'):
        raise ValueError('Unsupported Ming language.')
    if cfg.get('mingRevision') != REVISION or cfg.get('mingModel',MODEL)!=MODEL:
        raise ValueError('The selected Ming revision does not match the saved request.')
    root = Path(cfg['storage'])
    if sys.platform=='win32':
        from ming_native import FILE, REVISION as native_revision
        if REVISION != native_revision: raise ValueError('Wrong platform for this Ming checkpoint.')
        from voice_models import resolve
        return resolve(root,'ming3',MODEL)/FILE
    if sys.platform!='darwin':
        raise ValueError('Unsupported Ming runtime.')
    receipt = json.loads((root/'ming3-ready.json').read_text())
    if receipt.get('model') != MODEL or receipt.get('revision') != PIN:
        raise ValueError('Ming 3.0 model revision mismatch.')
    return root/'models'/MODEL


def inputs(item, instruction, language="yue"):
    profile = item['profile']
    reference = Path(profile['reference'])
    prompt = (profile.get('promptText') or '').strip()
    text = (item.get('text') or '').strip()
    if not text or not prompt or not reference.is_file() or profile.get('mixedReference'):
        raise ValueError('Ming 3.0 requires a script and a clean transcribed reference.')
    return dict(text=text, ref_audio=str(reference), ref_text=prompt,
                instruct=instruction(dialect='cantonese') if language=='yue' and instruction else None, lang_code='en' if language=='en' else 'zh')


def reference_audio(profile, reference):
    """Keep all source frames. Exclude only verified zero padding for this model."""
    import numpy as np
    import soundfile as sf
    coverage = profile.get('completeSpeechCoverage') or {}
    # Generic voices have their own transcript and complete bank WAV. Role
    # timing in a copied profile only describes the replaced source reference.
    if profile.get('transcriptSource')=='natural-voice-bank' or profile.get('naturalReferenceId'):
        return reference
    if not coverage or profile.get('paddingMethod')!='silence':
        return reference
    samples, rate = sf.read(reference,dtype='float32')
    source_rate = coverage['sampleRate']
    frames = round(coverage['speechFrames']*rate/source_rate)
    total = round((coverage['speechFrames']+coverage['paddingFrames'])*rate/source_rate)
    if rate!=RATE or samples.ndim!=1 or abs(total-len(samples))>1 or not 0<frames<=len(samples):
        raise ValueError('Inconsistent Ming reference coverage.')
    if np.any(samples[frames:]!=0):
        # Keep the complete recording if the processor changed the tail.
        return reference
    if frames<rate*.5 or sum(c.isalnum() for c in profile['promptText'])>14*frames/rate:
        raise ValueError('Insufficient reference for the Ming transcript.')
    return samples[:frames].copy()


def waveform_problem(audio, rate, text):
    """Reject extreme decoder failures before they can count as a usable take."""
    import numpy as np
    units = sum(1 for c in text if '\u3400'<=c<='\u9fff')
    duration = len(audio)/rate
    if not units:
        return None
    # Use wide limits. A single exclamation can be short. Never truncate speech.
    if duration<units*.085 or (duration<=.41 and units>=2):
        return 'Ming output is too short for the script.'
    if all(not c.isalnum() or '\u3400'<=c<='\u9fff' for c in text) and duration>max(3.,1.5+.65*units):
        return 'Ming output exceeds the script duration margin.'
    step = rate//50
    frames = audio[:len(audio)//step*step].reshape(-1,step)
    power = (frames**2).mean(axis=1)
    if not len(power) or (power>max(1.e-6, .0025*power.max())).sum()*.02<min(1.5,.056*units):
        return 'Insufficient active Ming audio.'
    return None


def synthesize(cfg, emit):
    from track_control import check
    weights = validate(cfg)
    check(cfg)
    native=sys.platform=='win32'
    count=len(cfg['items'])
    emit('配音','Ming 3.0 · '+('CPU' if native else 'MLX'),workID='tts',workCompleted=0,workTotal=count)
    if native:
        from ming_native import NativeMing
        model=NativeMing(weights)
        ming3_instruction=None
    else:
        if version('mlx-audio') != '0.6.13':
            raise ValueError('Ming 3.0 requires the tested mlx-audio build.')
        import mlx.core as mx
        from mlx_audio.tts.utils import load_model
        from mlx_audio.tts.models.bailingmm.bailingmm import ming3_instruction
        with contextlib.redirect_stdout(sys.stderr):
            model = load_model(str(weights))
    try:
        _render(cfg, emit, model, ming3_instruction, native)
    finally:
        if native:
            model.close()


def _render(cfg,emit,model,ming3_instruction,native):
    from track_control import check, UserSkipped
    from audio_fallback import healthy
    from fast_mode import basic_problems
    from speech_level import condition
    from atomic_files import write_json
    from normal_policy import finish_requested
    import numpy as np
    import soundfile as sf
    if not native:
        import mlx.core as mx
    count=len(cfg['items'])
    language=cfg['targetLanguage']
    failures = 0
    for position, item in enumerate(cfg['items'],1):
        check(cfg)
        if finish_requested(cfg):
            break
        path = Path(item['output'])
        start = time.monotonic()
        if not healthy(path):
            try:
                options = inputs(item, ming3_instruction,language)
                reference = reference_audio(item['profile'],options['ref_audio'])
                seed=int(item.get('seed') or 42)
                if native:
                    audio=model.generate(options['text'],language,reference,options['ref_text'],seed)
                    fragments=1
                else:
                    if not isinstance(reference,str):
                        options['ref_audio'] = mx.array(reference)
                    mx.random.seed(seed)
                    with contextlib.redirect_stdout(sys.stderr):
                        pieces = list(model.generate(**options))
                    if not pieces or any(p.sample_rate != RATE for p in pieces):
                        raise ValueError('No valid Ming output.')
                    audio = np.concatenate([np.asarray(p.audio).reshape(-1) for p in pieces])
                    fragments=len(pieces)
                if audio.size == 0 or not np.isfinite(audio).all():
                    raise ValueError('Invalid Ming waveform.')
                errors = basic_problems(audio, RATE, item['text'], item.get('targetSeconds'))
                if errors:
                    raise ValueError(', '.join(errors))
                reason = waveform_problem(audio, RATE, item['text'])
                if reason:
                    raise ValueError(reason)
                audio, level = condition(audio, RATE)
                check(cfg)
                temp = path.with_suffix('.partial.wav')
                sf.write(temp, audio, RATE, subtype='PCM_16')
                if not healthy(temp):
                    raise ValueError('The encoded Ming take failed the audio check.')
                write_json(path.with_suffix('.level.json'), level)
                write_json(path.with_suffix('.generation.json'), dict(revision=REVISION,status="completed",
                    referenceFrames=len(reference) if not isinstance(reference,str) else None,
                    peakMLXBytes=None if native else mx.get_peak_memory(),generatedSeconds=len(audio)/RATE,
                    seconds=time.monotonic()-start,fragments=fragments,dialect='cantonese' if language=='yue' else language))
                temp.replace(path)
            except UserSkipped:
                raise
            except (OSError, ValueError, RuntimeError) as exc:
                failures += 1
                write_json(path.with_suffix('.failure.json'), dict(error=str(exc)[:500],revision=REVISION,seconds=time.monotonic()-start))
                emit('配音需修正',str(exc)[:300])
            if not native and position % 8 == 0:
                mx.clear_cache()
        emit('配音',f'Ming 3.0 · {position}/{count}',workID='tts',workCompleted=position,
             workTotal=count,cueIndex=item.get('reviewIndex'),seconds=time.monotonic()-start)
    if failures:
        raise ValueError(f'Ming 3.0 failed on {failures} lines. Keep the other recordings.')


if __name__ == '__main__':
    from dubbing_runner import offline, emit
    offline()
    if sys.argv[1]=='probe':
        from mlx_audio.tts.utils import load_model
        with contextlib.redirect_stdout(sys.stderr):
            load_model(sys.argv[2])
        sys.exit(0)
    try:
        synthesize(json.loads(Path(sys.argv[2]).read_text()), emit)
    except Exception as error:
        emit('錯誤',str(error)[:500])
        raise
