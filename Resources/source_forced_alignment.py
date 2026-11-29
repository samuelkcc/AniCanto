"""Check uncertain, independently recognized turns before extracting voice references."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import unicodedata

REVISION = "corroborated-reference-alignment-1"
MODEL_ID = "qwen3-forced-aligner-4bit"
WINDOW_LIMIT = 6
TIME_LIMIT = 35 if sys.platform == "win32" else 10
EXTENSION = 0.24


def lexical(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())


def extension_range(words, text, witness, window):
    if not words or lexical("".join(word["text"] for word in words)) != lexical(text):
        return None
    if any(not math.isfinite(word["start"] + word["end"]) or word["end"] <= word["start"] for word in words):
        return None
    if any(left["end"] > right["start"] + .001 for left, right in zip(words, words[1:])):
        return None
    first, last = words[0]["start"], words[-1]["end"]
    head, tail = witness
    if (first < window[0] + .025 or last > window[1] - .025 or abs(first - head) > EXTENSION
            or abs(last - tail) > EXTENSION or last - first < .9 * (tail - head)):
        return None
    if head - first < .04 and last - tail < .04:
        return None
    return min(head, first), max(tail, last)


def refine(cfg, job, cues, audio, emit):
    from independent_voices import confirmed_source_range, own_voice_first, source_neighbors
    if cfg.get("sourceForcedAlignmentRevision") != REVISION or not own_voice_first(cfg) or cfg.get("sourceLanguage", "ja") != "ja" or cfg.get("editorRender"):
        return
    from model_catalog import resolve
    from runtime_paths import python_for
    try:
        folder = resolve(cfg["storage"], MODEL_ID)
    except ValueError:
        return
    python = python_for(cfg["storage"], "asr-runtime")
    if not python.is_file():
        return
    from track_control import check, UserSkipped
    from atomic_files import write_json
    from caption_gap445 import nonverbal
    # Bind to the source data and the frozen own-voice requests.
    identity = [REVISION, str(audio), audio.stat().st_size, audio.stat().st_mtime_ns]
    ledger_file = job / "source-forced-aligner.json"
    try:
        ledger = json.loads(ledger_file.read_text())
        if ledger.get("identity") != identity:
            return
    except FileNotFoundError:
        ledger = dict(identity=identity, reserved=[], ranges={})
    except (OSError, ValueError):
        return
    neighbors = source_neighbors(cues, True)
    items = []
    for index, cue in enumerate(cues):
        if not cue.get("enabled", True) or cue.get("mixedVoices") or cue.get("opEdKind") or cue.get("keepOriginal") or cue.get("preserveOriginalSpeech"):
            continue
        text = cue.get("japanese", "")
        witness = confirmed_source_range(cue)
        if not witness or nonverbal(text):
            continue
        # The caption-gap policy records agreement between source listening and sound analysis.
        if not cue.get("captionGapSpeech445"):
            continue
        head, tail = witness
        if not .2 <= tail - head <= 4:
            continue
        previous, following, left_join, right_join = neighbors.get(index, (None, None, None, None))
        if left_join is not None or right_join is not None:
            continue
        window = [max(cue["start"], head - .32, previous or 0),
                  min(cue["end"], tail + .32, following if following is not None else math.inf)]
        if window[1] - window[0] < .5 or not window[0] <= head < tail <= window[1]:
            continue
        key = hashlib.sha256(json.dumps([index, witness, window, text]).encode()).hexdigest()
        if key in ledger["ranges"]:
            cue["sourceAlignedReference"] = ledger["ranges"][key]
        elif key not in ledger["reserved"] and len(ledger["reserved"]) + len(items) < WINDOW_LIMIT:
            items.append(dict(key=key, text=text, window=window, witness=witness, index=index))
    if not items or ledger["reserved"]:
        return
    check(cfg)
    ledger["reserved"].extend(item["key"] for item in items)
    write_json(ledger_file, ledger)
    request = job / "forced-aligner-request.json"
    write_json(request, dict(model=str(folder), audio=str(audio), items=items))
    started = time.monotonic()
    try:
        env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
        result = subprocess.run([str(python), __file__, str(request)], timeout=TIME_LIMIT,
                                env=env, capture_output=True, text=True, check=True)
        check(cfg)
        evidence = json.loads(result.stdout)
        for item in items:
            words = evidence.get(item["key"], [])
            span = extension_range(words, item["text"], item["witness"], item["window"])
            if span:
                ledger["ranges"][item["key"]] = span
                cues[item["index"]]["sourceAlignedReference"] = span
        ledger["accepted"] = len(ledger["ranges"])
    except UserSkipped:
        raise
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        ledger["failure"] = type(error).__name__
    finally:
        ledger["elapsedSeconds"] = time.monotonic() - started
        write_json(ledger_file, ledger)


def mac_aligner(path):
    import mlx.core as mx
    from mlx_audio.stt.models.qwen3_asr import ForcedAlignerConfig, ForcedAlignerModel
    from mlx_audio.utils import apply_quantization, load_config, load_weights
    config = load_config(path)
    model = ForcedAlignerModel(ForcedAlignerConfig.from_dict(config))
    weights = model.sanitize(load_weights(path))
    apply_quantization(model, config, weights, model.model_quant_predicate)
    model.load_weights(list(weights.items()), strict=True)
    model.eval()
    mx.eval(model.parameters())
    model.post_load_hook(model, path)

    def align(audio, text):
        return [dict(text=word.text, start=word.start_time, end=word.end_time)
                for word in model.generate(audio=audio, text=text, language="Japanese")]

    return align


def worker(request):
    import contextlib
    import numpy as np
    import soundfile as sf
    from math import gcd
    from scipy.signal import resample_poly

    path = Path(request["model"])
    with contextlib.redirect_stdout(sys.stderr):
        if sys.platform == "win32":
            from native_forced_alignment import aligner
            align = aligner(path)
        else:
            align = mac_aligner(path)
        evidence = {}
        with sf.SoundFile(request["audio"]) as stream:
            rate = stream.samplerate
            for item in request["items"]:
                start, end = item["window"]
                stream.seek(round(start * rate))
                clip = stream.read(round(end * rate) - round(start * rate), dtype="float32", always_2d=True).mean(axis=1)
                if len(clip) != round(end * rate) - round(start * rate) or not np.isfinite(clip).all():
                    continue
                if rate != 16000:
                    factor = gcd(rate, 16000)
                    clip = resample_poly(clip, 16000 // factor, rate // factor)
                words = align(clip, item["text"])
                evidence[item["key"]] = [dict(text=w["text"], start=w["start"] + start, end=w["end"] + start) for w in words]
    print(json.dumps(evidence, ensure_ascii=False))


if __name__ == "__main__":
    worker(json.loads(Path(sys.argv[1]).read_text()))
