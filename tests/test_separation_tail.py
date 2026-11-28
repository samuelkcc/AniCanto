import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Resources'))
import dubbing
ROOT=Path(__file__).resolve().parents[1]
BIN=ROOT/'dist/AniCanto.app/Contents/Resources/bin'

def run(args):return subprocess.check_output([str(a) for a in args],stderr=subprocess.PIPE)

def metadata(path):return json.loads(run([BIN/'ffprobe','-v','error','-show_format','-show_streams','-of','json',path]))

class SeparationTailTests(unittest.TestCase):
 def cfg(self,root,duration=2):return dict(ffmpeg=str(BIN/'ffmpeg'),ffprobe=str(BIN/'ffprobe'),storage=str(root),video=str(root/'video.wav'),duration=duration)
 def wav(self,path,duration,channels=2):
  run([BIN/'ffmpeg','-v','error','-y','-f','lavfi','-i','sine=frequency=440:sample_rate=44100','-t',str(duration),'-ac',str(channels),'-c:a','pcm_f32le',path])
 def fixture(self,root,length=1.835):
  self.wav(root/'original.wav',length)
  for n in ('background.wav','dialogue.wav'):self.wav(root/n,length)
 def test_small_common_decoded_tail_is_padded_preserving_existing_samples(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);self.fixture(r);before=run([BIN/'ffmpeg','-v','error','-i',r/'dialogue.wav','-f','f32le','-'])
   events=[];dubbing.validate_stems(self.cfg(r),r,run,lambda *a:events.append(a))
   for n in ('background.wav','dialogue.wav'):
    self.assertAlmostEqual(float(metadata(r/n)['format']['duration']),2,places=5)
   after=run([BIN/'ffmpeg','-v','error','-i',r/'dialogue.wav','-f','f32le','-'])
   self.assertEqual(after[:len(before)],before)
   self.assertEqual(set(after[len(before):]),{0})
   self.assertEqual(len(events),1)
 def test_small_difference_without_source_proof_is_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);self.fixture(r);(r/'original.wav').unlink()
   with self.assertRaisesRegex(RuntimeError,'原音訊'):dubbing.validate_stems(self.cfg(r),r,run)
 def test_truncated_mono_or_disagreeing_stems_are_not_committed(self):
  for badlength,channels in [(1,2),(1.835,1),(1.9,2)]:
   with self.subTest(length=badlength,channels=channels),tempfile.TemporaryDirectory() as d:
    r=Path(d);self.fixture(r);self.wav(r/'dialogue.wav',badlength,channels)
    with self.assertRaises(RuntimeError):dubbing.validate_stems(self.cfg(r),r,run)
    self.assertFalse((r/'complete.json').exists())
 def test_uncommitted_valid_stems_recover_without_model_inference_and_bad_cache_regenerates(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);self.wav(r/'video.wav',2);cfg=self.cfg(r);events=[]
   with patch.object(dubbing,'model_job') as model:
    def produce(*args):
     out=Path(args[2]['out']);self.fixture(out,2)
    model.side_effect=produce
    bg,voice=dubbing.separate(cfg,run,lambda *a,**k:events.append(a));self.assertEqual(model.call_count,1)
    (bg.parent/'complete.json').unlink();self.fixture(bg.parent)
    dubbing.separate(cfg,run,lambda *a,**k:events.append(a));self.assertEqual(model.call_count,1)
    self.assertTrue((bg.parent/'complete.json').exists())
    self.wav(voice,1)
    dubbing.separate(cfg,run,lambda *a,**k:None);self.assertEqual(model.call_count,2)
 def test_new_extraction_pads_short_source_before_the_separator_runs(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);self.wav(r/'video.wav',1.835);cfg=self.cfg(r)
   def model(c,a,request,e):
    self.assertAlmostEqual(float(metadata(request['input'])['format']['duration']),2,places=5)
    out=Path(request['out']);self.fixture(out,2)
   with patch.object(dubbing,'model_job',side_effect=model):dubbing.separate(cfg,run,lambda *a,**k:None)

 def test_window_report_follows_completed_work(self):
  import dubbing_runner
  events=[]
  with patch('builtins.print',side_effect=lambda line,**kwargs:events.append(json.loads(line))):
   windows=dubbing_runner.separation_windows(['first','second'])
   self.assertEqual(next(windows),'first')
   self.assertEqual(events,[])
   self.assertEqual(next(windows),'second')
   self.assertEqual([row['separationWindowsCompleted'] for row in events],[1])
   self.assertEqual(list(windows),[])
  self.assertEqual([row['separationWindowsCompleted'] for row in events],[1,2])
  self.assertEqual([row['separationWindowsTotal'] for row in events],[2,2])

 def test_validated_blocks_resume_without_repeating_completed_inference(self):
  import separation_blocks as blocks
  import soundfile as sf
  import numpy as np
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);source=root/'source.wav'
   pcm=np.column_stack((np.arange(19),-np.arange(19))).astype('int16')
   sf.write(source,pcm,blocks.RATE,subtype='PCM_16')
   calls=[]
   def infer(input_path,out,first,frames,total):
    audio,rate=sf.read(input_path,dtype='float32',always_2d=True)
    calls.append(first)
    if first==7 and calls==[0,7]:raise RuntimeError('fixture interruption')
    for name in blocks.TRACKS:sf.write(out/name,audio,rate,subtype='FLOAT')
   with patch.object(blocks,'BLOCK_FRAMES',7),patch.object(blocks,'CONTEXT_FRAMES',2):
    with self.assertRaisesRegex(RuntimeError,'interruption'):
     blocks.separate(source,root,'model',infer,lambda *_:None)
    self.assertFalse((root/'background.wav').exists())
    progress=[]
    blocks.separate(source,root,'model',infer,lambda a,b:progress.append((a,b)))
    self.assertEqual(calls,[0,7,7,14]);self.assertEqual(progress,[(7,19),(14,19),(19,19)])
    for name in blocks.TRACKS:
     samples,rate=sf.read(root/name,always_2d=True)
     np.testing.assert_array_equal(samples,pcm/32768)
    corrupt=root/blocks.REVISION/'7'/'background.wav'
    sf.write(corrupt,np.zeros((7,2)),blocks.RATE,subtype='FLOAT')
    blocks.separate(source,root,'model',infer,lambda *_:None)
    self.assertEqual(calls,[0,7,7,14,7])

 def test_model_failure_uses_source_only_after_extraction(self):
  from review_notices import project
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);self.wav(root/'video.wav',2);cfg=self.cfg(root)
   with patch.object(dubbing,'model_job',side_effect=RuntimeError('model stopped')):
    dubbing.prepare_conversion_separation(cfg,root,run,lambda *a,**kw:None)
   self.assertTrue(cfg['_sourceSeparationFallback'])
   self.assertEqual(cfg['backgroundPath'],'')
   self.assertTrue(Path(cfg['dialoguePath']).is_file())
   self.assertFalse((Path(cfg['dialoguePath']).parent/'complete.json').exists())
   self.assertEqual(project(root)[0]['code'],'source-separation-fallback')
   with patch.object(dubbing,'model_job',side_effect=RuntimeError('no space left on device')):
    with self.assertRaisesRegex(RuntimeError,'no space left'):
     dubbing.prepare_conversion_separation(cfg,root,run,lambda *a,**kw:None)

 def test_desktop_worker_deadlines_require_new_separation_windows(self):
  import runtime_paths
  sys.path.insert(0,str(ROOT/'windows'))
  try:import shared_backend
  finally:sys.path.pop(0)
  launch=subprocess.Popen
  with tempfile.TemporaryDirectory() as scratch:
   root=Path(scratch)
   (root/'separator-ready.json').write_text('{}')
   child=root/'shared_inference.py'
   child.write_text('''import json, sys, time
from pathlib import Path
request = json.loads(Path(sys.argv[-1]).read_text())
for index in range(18 if not request['stalled'] else 100):
    count = 1 if request['stalled'] else index + 1
    print(json.dumps({'separationWindowsCompleted': count, 'separationWindowsTotal': 18}), flush=True)
    time.sleep(.15)
''')
   cfg=dict(storage=scratch,ffmpeg=str(BIN/'ffmpeg'),modelStallSeconds=.9)
   for boundary in (dubbing._run_model_job,shared_backend.run_model_job):
    for stalled in (False,True):
     with self.subTest(boundary=boundary.__module__,stalled=stalled):
      out=root/f'{boundary.__module__}-{stalled}';out.mkdir()
      request=dict(out=str(out),stalled=stalled)
      start=time.monotonic()
      with patch.object(shared_backend,'HERE',root), \
           patch.object(shared_backend,'launch_spec',return_value=(Path(sys.executable),request)), \
           patch.object(runtime_paths,'python_for',return_value=Path(sys.executable)), \
           patch.object(subprocess,'Popen',side_effect=lambda args,**kwargs:launch([args[0],str(child),*args[2:]],**kwargs)):
       if stalled:
        with self.assertRaisesRegex(RuntimeError,'進度等待上限|no new progress'):
         boundary(cfg,'separate',request,lambda *a,**kw:None)
        self.assertLess(time.monotonic()-start,12)
       else:
        boundary(cfg,'separate',request,lambda *a,**kw:None)
        self.assertGreater(time.monotonic()-start,2)
if __name__=='__main__':unittest.main()
