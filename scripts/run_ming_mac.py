"""Run the isolated Mac preview through the shared submission and conversion worker."""
import argparse
from pathlib import Path
import json
import os
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('video',type=Path)
    parser.add_argument('--model', required=True, help='Installed MLX translation model ID')
    parser.add_argument('--prepare-only',action='store_true')
    parser.add_argument('--start', type=float, default=0.)
    parser.add_argument('--limit', type=float, default=0.)
    args = parser.parse_args()
    work = args.work.resolve()
    work.relative_to(ROOT/'temp')
    if sys.platform != 'darwin' or not args.model.startswith('mlx:'):
        raise ValueError('The preview requires macOS and a local MLX text model.')
    storage = work/'storage'
    resources = work/'mac/Resources'
    video = args.video.resolve(strict=True)
    video.relative_to(work/'source')
    if storage.is_symlink() or not (storage/'ming3-ready.json').is_file():
        raise ValueError('Stage the isolated Mac preview first.')
    sys.path[:0] = [str(resources),str(ROOT/'windows'),str(ROOT/'studio')]
    os.environ.update(CANTOSYNC_SHARED_RESOURCES=str(resources),PYTHONPATH=os.pathsep.join(sys.path[:3]),TMPDIR=str(work),
                      HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',PYTHONDONTWRITEBYTECODE='1')
    os.environ.pop('CANTOSYNC_CORE',None)
    from backend import Studio
    import ming3, studio_core, worker
    from source_language import metadata
    path = work/f'request-{args.start}-{args.limit}.json'
    if not path.exists():
        app = Studio(storage,resources,platform='darwin',helper=storage/'helper')
        app.store.mode = 'basic'
        app.store.settings.update(ttsBackend='ming3',selectedEngines=['ming3'],defaultAudioEngine='ming3',
            dubLanguages=['yue'],subtitleModes=['yue'],model=args.model,exportFolder=str(work/'out'),
            mingRevision=ming3.REVISION,startOffset=args.start,limit=args.limit)
        app.store.add([str(video)])
        row = next(row for row in app.store.queue if row['video']==str(video))
        cfg = json.loads(Path(app.store.submit(row,force_new=True)).read_text())
        for binary in ('ffprobe','ffmpeg'):
            cfg[binary] = str((ROOT/'dist/AniCanto.app/Contents/Resources/bin'/binary).resolve(strict=True))
        meta = json.loads(worker.run([cfg['ffprobe'],'-v','error','-show_format','-show_streams','-of','json',video]))
        audio = metadata(meta)
        cfg.update(sourceAudioStream=audio['stream'],port=1)
        if audio['language']:
            cfg['sourceLanguage']=audio['language']
        studio_core.freeze(cfg)
        worker.atomic_json(path,cfg)
    cfg = json.loads(path.read_text())
    if (cfg['video'] != str(video) or cfg['model'] != args.model or cfg['selectedEngines']!=['ming3']
        or cfg['storage']!=str(storage) or cfg['exportFolder']!=str(work/'out')
        or cfg['startOffset']!=args.start or cfg['limit']!=args.limit):
        raise ValueError('Use an independent workspace for a different request.')
    cfg['executable']=str((ROOT/'dist/AniCanto.app/Contents/MacOS/AniCanto-worker').resolve(strict=True))
    ming3.validate(cfg)
    print('Frozen',path,cfg['productionPlan'],flush=True)
    if args.prepare_only:
        return
    ready = work/f'{uuid.uuid4().hex}.ready'
    with (work/'translation.log').open('a') as log:
        proc = subprocess.Popen([storage/'text-runtime/bin/python3',resources/'mlx_text.py',
            'serve',storage,'--ready',ready,'--token',uuid.uuid4().hex],stdout=log,stderr=log)
        try:
            for _ in range(300):
                if ready.is_file() or proc.poll() is not None:
                    break
                time.sleep(.1)
            os.environ['CANTOSYNC_MLX_PORT']=str(json.loads(ready.read_text())['port'])
            worker.convert(cfg)
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait()


if __name__=='__main__':
    main()
