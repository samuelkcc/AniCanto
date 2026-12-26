"""Prepare the opt-in macOS test worker. Leave the installed catalogue and products alone."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODEL = 'ming3-0.5b-8bit'
REPO = 'mlx-community/Ming-3.0-tts-0.5B-8bit'
PIN = 'd0d1da6f627e4b3f20cc2db6ba4aee86d45343ad'


def verify_weights(folder):
    files = json.loads((ROOT/'docs/DESKTOP-459-TRIAL-MODELS.json').read_text())['files']
    selected = [f for f in files if f'/resolve/{PIN}/' in f['url'] and REPO in f['url']]
    if len(selected) != 13:
        raise ValueError('Incomplete Ming inventory')
    for item in selected:
        p = folder/item['file']
        if p.stat().st_size != item['bytes']:
            raise ValueError(f'Incorrect size for {p.name}')
        with p.open('rb') as fp:
            h = hashlib.sha256()
            for block in iter(lambda: fp.read(1048576), b''):
                h.update(block)
        if h.hexdigest() != item['sha256']:
            raise ValueError(f'Incorrect digest for {p.name}')
    return selected


def stage(work, weights, runtime, library=None):
    if sys.platform != 'darwin' or platform.machine() != 'arm64':
        raise SystemExit('This preview requires a Mac with Apple silicon.')
    work = work.resolve()
    work.relative_to(ROOT/'temp')
    if work == ROOT/'temp':
        raise ValueError('Use an isolated workspace below temp.')
    storage = work/'storage'
    storage.mkdir(parents=True, exist_ok=True)
    resources = work/'mac/Resources'
    core = work/'mac/core'
    inventory = verify_weights(weights)
    subprocess.run([runtime/'bin/python3','-c',
        "from importlib.metadata import version; assert version('mlx-audio') == '0.6.13'"], check=True)
    links = {storage/'ming3-runtime':runtime, storage/'models'/MODEL:weights}
    if library:
        names = ('runtime','text-runtime','separator-runtime','asr-runtime','runtime-receipts',
                 'asr-ready.json','mlx-text-ready.json','speech-ready.json','separator-ready.json',
                 'models/whisper-large-v3','models/qwen35-mlx','models/qwen3-asr','models/speakers',
                 'models/separator','models/variants/qwen3-forced-aligner-4bit','models/variants/whisper-large-v3-mlx')
        for name in names:
            src = (library/name).resolve(strict=True)
            links[storage/name] = src
        choices = json.loads((library/'model-selections.json').read_text())
        destination = storage/'model-selections.json'
        if not destination.exists():
            destination.write_text(json.dumps({k:choices[k] for k in
                ('text','asr','speechAccelerator','speech','referenceSpeech') if k in choices}))
    for link, src in links.items():
        link.parent.mkdir(parents=True,exist_ok=True)
        if not link.is_symlink():
            link.symlink_to(src.resolve(), target_is_directory=src.is_dir())
        if link.resolve(strict=True) != src.resolve(strict=True):
            raise ValueError('Unexpected model or runtime directory')
    resources.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT/'Resources',resources,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    shutil.copytree(ROOT/'core',core,dirs_exist_ok=True,ignore=shutil.ignore_patterns('target','.git'))
    path = resources/'production-contract.json'
    contract = json.loads(path.read_text())
    contract['engines']=[e for e in contract['engines'] if e['id']!='ming3']
    contract['engines'].append(dict(id='ming3',kind='ming3',title='Ming 3.0 TTS 0.5B · 8-bit',
        shortTitle='Ming 3.0',languages=['yue'],download='1.62 GB',memory='Mac preview'))
    path.write_text(json.dumps(contract,indent=2)+'\n')
    subprocess.run(['cargo','build','--offline','--locked','--manifest-path',core/'Cargo.toml',
                    '--target-dir',work/'rust','--bin','anicanto-core'],check=True)
    (resources/'bin').mkdir(exist_ok=True)
    shutil.copy2(work/'rust/debug/anicanto-core',resources/'bin/anicanto-core')
    (storage/'ming3-ready.json').write_text(json.dumps(dict(model=MODEL,revision=PIN,files=inventory),indent=2))
    print('Mac preview ready.',resources)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('work','weights','runtime'):
        parser.add_argument(arg,type=Path)
    parser.add_argument('--library', type=Path)
    stage(**vars(parser.parse_args()))
