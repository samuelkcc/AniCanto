"""Recover corrupt broad source clocks in finite audio windows. No OCR clocks."""
import hashlib,json,math,re,time
from pathlib import Path
REVISION='bounded-source-clock-263'
COVERAGE_REVISION='verified-source-clock-coverage-1'
MAX_WINDOWS=12
WINDOW_SECONDS=8.0

def enabled(cfg):return cfg.get('sourceClockRecoveryRevision')==REVISION

def coverage_enabled(cfg):
 return cfg.get('sourceClockCoverageRevision')==COVERAGE_REVISION

def overlaps(start,end,rows):
 return any(start<row['end'] and end>row['start'] for row in rows)

def readable(audio,window,unknown):
 start,end=window['listenStart'],window['listenEnd']
 return 0<=round(start*16000)<round(end*16000)<=len(audio) and not overlaps(start,end,unknown)

def suspect(row,language='ja'):
 a,b=row.get('start',0),row.get('end',0);text=''.join(c for c in row.get('text','') if c.isalnum())
 if not text or b-a<7 or row.get('manual'):return False
 # A sustained cry or sung vowel is not a defective dialogue clock.
 if re.fullmatch(r'[あぁアァうぅウゥえぇエェおぉオォんンー]+',text):return False
 stretched=any(w.get('end',0)-w.get('start',0)>max(3.5,1.2*sum(c.isalnum() for c in w.get('word',''))) for w in row.get('words',[]))
 foreign=language=='ja' and bool(re.search(r'[\u0400-\u04ff]',text))
 return stretched and (len(text)/(b-a)<2 or foreign)

def windows(row,duration):
 a=max(0.,float(row['start']));b=min(float(duration),float(row['end']));result=[]
 while a<b-.001:
  end=min(b,a+WINDOW_SECONDS);result.append(dict(start=a,end=end,listenStart=max(0,a-.35),listenEnd=min(float(duration),end+.35)));a=end
 return result

def accepted(segments,window,healthy):
 result=[]
 for segment in segments:
  words=[]
  for w in segment.words or []:
   a=float(w.start)+window['listenStart'];b=float(w.end)+window['listenStart'];mid=(a+b)/2
   if not all(math.isfinite(x) for x in (a,b)) or b<a:continue
   if not window['start']<=mid<window['end']:continue
   if a<window['listenStart'] or b>window['listenEnd']+.01:continue
   if any(min(b,r['end'])-max(a,r['start'])>.04 for r in healthy):continue
   words.append(dict(start=a,end=b,word=w.word,probability=float(w.probability)))
  if not words or not any(w['end']>w['start'] for w in words):continue
  if any(words[i]['start']<words[i-1]['start'] or words[i]['start']<words[i-1]['end']-.04 for i in range(1,len(words))):continue
  row=dict(start=words[0]['start'],end=words[-1]['end'],text=''.join(w['word'] for w in words),words=words)
  if row['end']<=row['start'] or suspect(row) or any(w['end']-w['start']>max(2.,.65*sum(c.isalnum() for c in w['word'])) for w in words):continue
  if sum(w['probability'] for w in words)/len(words)<.55 or re.search(r'ご視聴ありがとうございました|チャンネル登録|[\u0400-\u04ff]',row['text']):continue
  result.append(dict(row,sourceClockRepaired=True,sourceClockRecovery=REVISION))
 return result

def listen(model,audio,window,healthy,cfg,emit,path,saved,key):
 from atomic_files import write_json
 from track_control import check,UserSkipped
 record=saved['windows'].get(key)
 if record is not None:return record.get('rows',[]) if record.get('status')=='complete' else []
 if saved['attempts']>=MAX_WINDOWS or saved['spentSeconds']>=90:return []
 # Reserve first. Resume cannot refund a failed or interrupted inference.
 check(cfg)
 record=dict(status='reserved',window=window,rows=[]);saved['windows'][key]=record;saved['attempts']+=1;saved['activeSince']=time.time();write_json(path,saved)
 started=time.monotonic()
 try:
  emit('原聲時間覆核',f"局部辨識 {saved['attempts']}/{MAX_WINDOWS} · {window['start']:.2f}–{window['end']:.2f} 秒；保留已完成資料。",.27)
  decoded,_=model.transcribe(audio[round(window['listenStart']*16000):round(window['listenEnd']*16000)],language=cfg.get('sourceLanguage','ja'),word_timestamps=True,vad_filter=False,condition_on_previous_text=False,beam_size=5,max_new_tokens=256)
  fresh=accepted(decoded,window,healthy);check(cfg)
  record.update(status='complete' if fresh else 'unconfirmed',rows=fresh)
 except UserSkipped:raise
 except (OSError,RuntimeError,ValueError) as error:record.update(status='unconfirmed',error=str(error)[:200])
 finally:saved['spentSeconds']+=time.monotonic()-started;saved.pop('activeSince',None);write_json(path,saved)
 return record['rows']

def repair(model,audio,rows,cfg,job,emit,unknown=()):
 if not enabled(cfg) or cfg.get('editorRender'):return rows
 from types import SimpleNamespace
 from atomic_files import write_json
 from caption_gap445 import ledger_for
 path=Path(job)/'source-clock-recovery.json'
 saved=ledger_for(SimpleNamespace(atomic_json=write_json),job)
 if saved is None:return rows
 result=[];healthy=[r for r in rows if not suspect(r,cfg.get('sourceLanguage','ja'))]
 for row in rows:
  if not suspect(row,cfg.get('sourceLanguage','ja')):result.append(row);continue
  replacements=[];unresolved=[]
  for window in windows(row,cfg['duration']):
   key=hashlib.sha256(json.dumps([REVISION,cfg.get('speechModel'),cfg.get('_sourceClockModelRevision'),cfg.get('sourceLanguage','ja'),row,window],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
   fresh=listen(model,audio,window,healthy,cfg,emit,path,saved,key) if readable(audio,window,unknown) else []
   if fresh:replacements.extend(fresh)
   else:unresolved.append(window)
  result.extend(replacements)
  for window in unresolved:
   # These are explicit unresolved AUDIO windows, not fabricated word clocks.
   # Keep the original hypothesis for diagnostics, never translate its corrupt text.
   result.append(dict(start=window['start'],end=window['end'],text='',words=[],sourceClockOriginal=row,
    sourceClockUnconfirmed=True,sourceClockRecovery=REVISION,sourceClockRecoveryIncomplete=True))
 return sorted(result,key=lambda x:(x['start'],x['end']))


def owns_turn(cfg, speech, start, end, spans):
 """Allow small subtitle lead or lag only with measured speech on both edges."""
 a,b=speech['start'],speech['end']
 if start<=a<b<=end:return True
 from desktop_voice_guard import enabled as current
 if not current(cfg) or b<=a or a<start-.15 or b>end+.15:return False
 if min(b,end)-max(a,start)<.8*(b-a):return False
 if not speech['words'] or not all(.8<=w['probability']<=1 for w in speech['words']):return False
 return any(r['start']<=a+.03 and r['end']>=b-.03 for r in spans)


def recover_caption_windows(model, audio, rows, captions, spans, cfg, job, emit, unknown):
 """Recover a missed authored turn only from its own corroborated audio."""
 from types import SimpleNamespace
 from atomic_files import write_json
 from caption_gap445 import audio_digest, ledger_for, lexical, nonverbal
 from dialogue import caption_context, spoken_caption
 from independent_voices import maximum_reference_seconds
 from opening import local_ranges
 import wave

 if not enabled(cfg) or cfg.get('editorRender'):return rows
 saved=ledger_for(SimpleNamespace(atomic_json=write_json),job)
 if saved is None:return rows
 language=cfg.get('sourceLanguage','ja')
 captions=caption_context(captions)
 protected=local_ranges(cfg)
 result=list(rows)
 path=Path(job)/'source-clock-recovery.json'
 source=Path(job)/'japanese-original.wav'
 for caption in captions:
  start,end=caption['start'],caption['end']
  if not (.18<=end-start<=maximum_reference_seconds(cfg) and spoken_caption(caption['text'])
          and overlaps(start,end,spans)):
   continue
  neighbors=[row for row in captions if row is not caption]+result+protected
  if overlaps(start,end,neighbors):continue
  window=dict(start=start,end=end,
              listenStart=max([0.,start-.35]+[row['end'] for row in neighbors if row['end']<=start]),
              listenEnd=min([cfg['duration'],end+.35]+[row['start'] for row in neighbors if row['start']>=end]))
  if not readable(audio,window,unknown):continue
  try:digest=audio_digest(source,window['listenStart'],window['listenEnd'])
  except (OSError,ValueError,wave.Error):continue
  key=hashlib.sha256(json.dumps([COVERAGE_REVISION,'authored-window',cfg.get('speechModel'),cfg.get('_sourceClockModelRevision'),language,window,digest],sort_keys=True).encode()).hexdigest()
  fresh=listen(model,audio,window,neighbors,cfg,emit,path,saved,key)
  if len(fresh)!=1:continue
  speech=fresh[0];a,b=speech['start'],speech['end'];words=lexical(speech['text'])
  if (nonverbal(speech['text']) or len(words)<2 or re.fullmatch(r'(.{1,4})\1{3,}',words)
          or (language=='ja' and not re.search(r'[\u3040-\u30ff\u3400-\u9fff]',words))
          or sum(word['probability'] for word in speech['words'])/len(speech['words'])<.65
          or not owns_turn(cfg,speech,start,end,spans) or not .18<=b-a<=maximum_reference_seconds(cfg)
          or sum(max(0,min(b,r['end'])-max(a,r['start'])) for r in spans)<.5*(b-a)
          or a-window['listenStart']<.02 or window['listenEnd']-b<.02
          or overlaps(a,b,neighbors)):
   continue
  result.append(dict(speech,originalReferenceEvidence='bounded-authored-audio-window'))
 return sorted(result,key=lambda row:(row['start'],row['end']))
