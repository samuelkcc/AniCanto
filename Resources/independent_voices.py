"""Per-line original references with optional verified speaker matching.

Each reference is bounded to its own source utterance. New versioned requests
use digital silence for the engine floor. Legacy requests retain their saved
room-tone rule. Energy thresholds alone cannot certify an external actor.
"""
from fast_mode import enabled as one_pass

import reference_padding as padding

import hashlib,json,math,time
from pathlib import Path

REVISION='independent-source-lines-native-2-scene-tone'
PADDING_REVISION342='own-utterance-zero-padding-342'
REFERENCE_REVISION342='independent-source-lines-own-padding-342'
IDENTITY_REVISION379='own-reference-bytes-379'
WINDOW_REVISION='confirmed-owned-reference-window-1'
MEASURED_WINDOW_REVISION='measured-own-source-utterance-2'
COMPLETE_WINDOW_REVISION='complete-own-source-utterance-3'
SOURCE_WINDOW_REVISION='complete-own-source-utterance-4'
LEGACY_OWN_VOICE_REVISION='complete-own-source-utterance-5'
OWN_VOICE_REVISION='complete-own-source-utterance-6'
SOURCE_WINDOW_REVISIONS=(SOURCE_WINDOW_REVISION,LEGACY_OWN_VOICE_REVISION,OWN_VOICE_REVISION)
COMPLETE_REVISIONS=(COMPLETE_WINDOW_REVISION,*SOURCE_WINDOW_REVISIONS)
MEASURED_REVISIONS=(MEASURED_WINDOW_REVISION,*COMPLETE_REVISIONS)
MAXIMUM_REFERENCE_SECONDS=10
MINIMUM_SPEECH_SECONDS=.12
MISSING_SPEECH_CLOCK='未能確認本句原聲嘅發聲時間；未使用字幕時間作聲線參考。'
INCOMPLETE_SPEECH_REFERENCE='本句原聲未能完整取樣，請在校對報告檢查。'
LONG_SPEECH_REFERENCE='本句原聲超過十秒，未有使用截短的聲線參考。'


def owned_window(cfg):return cfg.get('voiceReferenceWindowRevision') in (WINDOW_REVISION,*MEASURED_REVISIONS)

def own_voice_first(cfg):return cfg.get('voiceReferenceWindowRevision') in (LEGACY_OWN_VOICE_REVISION,OWN_VOICE_REVISION)

def maximum_reference_seconds(cfg):
    if own_voice_first(cfg) and cfg.get('ttsBackend')=='drama3' and cfg.get('drama3Model')=='drama3-35b-4bit':
        return 12
    return MAXIMUM_REFERENCE_SECONDS


def speech_join(left,right):
    """Resolve only a small clock overlap between distinct recognized turns."""
    if not left or not right:return None
    (a,b),left_text=left
    (c,d),right_text=right
    if a<c<b<d and b-c<=.020000001 and left_text and right_text and left_text!=right_text:
        return (b+c)/2
    return None

def confirmed_source_range(cue):
    if (cue.get('timingSource') != 'japanese-audio' or cue.get('sourceClockUnconfirmed')
            or cue.get('sourceClockFallback') or cue.get('captionOnly') or cue.get('subtitleContentOnlyGap')):
        return None
    try:
        start,end=float(cue['sourceVoiceStart']),float(cue['sourceVoiceEnd'])
    except (KeyError,TypeError,ValueError):
        return None
    if math.isfinite(start+end) and 0<=start<end:
        return start,end


def source_neighbors(cues, resolve_join=False):
    from itertools import pairwise
    bounds={}
    measured=((index, span, str(cue.get('japanese') or '').strip(), cue.get('mixedVoices')) for index,cue in enumerate(cues) if (span:=confirmed_source_range(cue)))
    for (left,left_span,left_text,left_mixed),(right,right_span,right_text,right_mixed) in pairwise(measured):
        boundary=(speech_join((left_span,left_text),(right_span,right_text))
                  if resolve_join and not left_mixed and not right_mixed else None)
        bounds[left]=bounds.get(left,(None,None,None,None))[0],right_span[0],bounds.get(left,(None,None,None,None))[2],boundary
        bounds[right]=left_span[1],None,boundary,None
    return bounds


def reference_window(cfg,cue,duration,neighbor_bounds=(None,None)):
    """Keep measured source ownership separate from delivery placement."""
    start,end=float(cue['start']),float(cue['end'])
    if not math.isfinite(start+end) or start<0 or end<=start:
        raise ValueError('本句原聲範圍無效。')
    left,right=start,end
    confirmed=False
    revision=cfg.get('voiceReferenceWindowRevision')
    complete=revision in COMPLETE_REVISIONS
    measured=revision in MEASURED_REVISIONS
    if revision in SOURCE_WINDOW_REVISIONS:
        span=confirmed_source_range(cue)
        if span is None:
            raise ValueError(MISSING_SPEECH_CLOCK)
        a,b=span
        previous_end,next_start,*joins=neighbor_bounds
        left_join,right_join=joins if joins and own_voice_first(cfg) else (None,None)
        if left_join is not None:a=left_join
        if right_join is not None:b=right_join
        if (max(start,a)>=min(end,b) or (left_join is None and previous_end is not None and a<previous_end-1e-9)
                or (right_join is None and next_start is not None and b>next_start+1e-9)):
            raise ValueError(MISSING_SPEECH_CLOCK)
        if own_voice_first(cfg) and left_join is None and right_join is None:
            proposal=cue.get('sourceAlignedReference')
            if isinstance(proposal,(list,tuple)) and len(proposal)==2:
                x,y=proposal
                if (max(start,a-.241,previous_end or 0)<=x<=a<b<=y<=min(end,b+.241,duration,next_start or duration)
                        and y-x<=maximum_reference_seconds(cfg)):
                    a,b=x,y
        left,right,confirmed=a,b,True
    start_key,end_key=('sourceVoiceStart','sourceVoiceEnd') if measured else ('speechStart','speechEnd')
    if revision not in SOURCE_WINDOW_REVISIONS:
        try:
            a,b=float(cue.get(start_key)),float(cue.get(end_key))
            confirmed=(not cue.get('sourceClockUnconfirmed') and math.isfinite(a+b)
                       and start<=a<b<=end)
            if confirmed:
                left,right=(a,b) if measured else (max(start,a-.06),min(end,b+.1))
        except (TypeError,ValueError):pass
    if measured and (not confirmed or cue.get('sourceClockFallback')):
        raise ValueError(MISSING_SPEECH_CLOCK)
    if complete:
        maximum=maximum_reference_seconds(cfg)
        if right-left > maximum+1e-9:
            raise ValueError(LONG_SPEECH_REFERENCE if maximum==MAXIMUM_REFERENCE_SECONDS else 'Original speech exceeds the reference limit (12 seconds).')
        if right>duration or right-left+1e-9<MINIMUM_SPEECH_SECONDS:raise ValueError(INCOMPLETE_SPEECH_REFERENCE)
        return left,right,confirmed
    return left,min(right,left+8,duration),confirmed

def content_bound(cfg):return cfg.get('voiceReferenceIdentityRevision')==IDENTITY_REVISION379


def own_padding(cfg):
    return cfg.get('voiceReferencePaddingRevision') == PADDING_REVISION342


def policy_revision(cfg):
    return REFERENCE_REVISION342 if own_padding(cfg) else REVISION


# One reference is one cue's own utterance, so the wording that cue already owns is
# the cheapest honest transcript of that clip. Guard it anyway: the clip must really
# cover the cue window, the wording must be in the spoken source language, and no
# source policy may have already set that wording aside.
SOURCE_SCRIPT={'ja':'ja','zh':'zh','yue':'zh','en':'en'}


def cue_wording(cue,profile,language,window_revision=None):
    """Return this cue's own source wording, or an empty string when it is not safe."""
    from primary_source import language as script
    if any(cue.get(key) for key in ('captionOnly','subtitleContentOnlyGap','sourcePolicyBlocked','sourceClockUnconfirmed')):return ''
    try:
        if window_revision in MEASURED_REVISIONS:
            window=float(cue['sourceVoiceEnd'])-float(cue['sourceVoiceStart'])
        else:
            window=float(cue.get('speechEnd',cue['end']))-float(cue.get('speechStart',cue['start']))
        covered=float(profile.get('originalReferenceSeconds',0))
    except (KeyError,TypeError,ValueError):return ''
    if covered+.05<window:return ''
    wanted=SOURCE_SCRIPT.get(language,'ja')
    wording=(cue.get('japanese',''),)
    if window_revision not in COMPLETE_REVISIONS:wording+=((cue.get('primarySource') or {}).get('text',''),)
    for text in wording:
        text=str(text or '').strip()
        if text and script(text)==wanted:return text
    return ''


def prepare(cfg, emit):
    import numpy as np
    import soundfile as sf
    from reference_quality import measure
    source=Path(cfg['audio']);job=Path(cfg['job']);root=Path(cfg['storage'])
    profiles=[];assignments=[]
    revision=cfg.get('voiceReferenceWindowRevision')
    complete=revision in COMPLETE_REVISIONS
    neighbors=source_neighbors(cfg['cues'], own_voice_first(cfg)) if revision in SOURCE_WINDOW_REVISIONS else {}
    source_sha=None
    if owned_window(cfg):
        with source.open('rb') as handle:source_sha=hashlib.file_digest(handle,'sha256').hexdigest()
    with sf.SoundFile(source) as stream:
        sr=stream.samplerate;duration=stream.frames/sr
        for index,cue in enumerate(cfg['cues']):
            if not cue.get('enabled',True) or cue.get('subtitleContentOnlyGap') or cue.get('captionOnly'):continue
            ident=f'line-{job.name}-{index+1}'
            profile=dict(id=ident,name=f'第 {index+1} 句原聲',reference='',promptText='',language=cfg.get('sourceLanguage','ja'),referenceCandidates=[],referenceRanges=[],identityStatus='independent',sourceIndex=index)
            if not owned_window(cfg):
                a=float(cue.get('speechStart',cue['start']));b=min(float(cue.get('speechEnd',cue['end'])),a+8,duration)
            try:
                confirmed=False
                if owned_window(cfg):a,b,confirmed=reference_window(cfg,cue,duration,neighbors.get(index,(None,None)))
                if not math.isfinite(a+b) or a<0 or b<=a:raise ValueError('本句原聲範圍無效。')
                first,last=round(a*sr),round(b*sr)
                stream.seek(first);clip=stream.read(max(1,last-first),dtype='float32',always_2d=True).mean(axis=1)
                if not len(clip):raise ValueError('本句未有有效原聲。')
                if complete and (len(clip)!=last-first or not np.isfinite(clip).all() or not np.any(np.abs(clip)>=1/32768)):
                    raise ValueError(INCOMPLETE_SPEECH_REFERENCE)
                quality=dict(warnings=[],qualityChecked=False) if one_pass(cfg) else measure(clip,sr)
                actual=len(clip)/sr;short=actual<3
                # Keep source-bandwidth PCM and expose actual speech length.
                need=max(0,round(padding.MINIMUM_SECONDS*sr)-len(clip)) if short or complete else 0
                if need and (own_padding(cfg) or owned_window(cfg)):
                    padded=np.pad(clip,(0,need));padding_method='silence';padding_range=None
                elif need:
                    def reader(fill_start,fill_end,stream=stream,sr=sr):
                        stream.seek(round(fill_start*sr));return stream.read(max(1,round(fill_end*sr)-round(fill_start*sr)),dtype='float32',always_2d=True).mean(axis=1)
                    padded,padding_method,padding_range=padding.pad(clip,sr,b,need,reader,cfg['cues'],duration)
                else:padded,padding_method,padding_range=clip,'none',None
                key=hashlib.sha256(json.dumps([policy_revision(cfg),str(source),source.stat().st_size,source.stat().st_mtime_ns,index,a,b]).encode()).hexdigest()[:20]
                if owned_window(cfg):key=hashlib.sha256((key+cfg['voiceReferenceWindowRevision']+source_sha).encode()).hexdigest()[:24]
                if content_bound(cfg):key=hashlib.sha256((key+hashlib.sha256(padded.tobytes()).hexdigest()).encode()).hexdigest()[:24]
                folder=job/'line-references'/key;folder.mkdir(parents=True,exist_ok=True)
                target=folder/'reference.wav'
                if not target.exists():
                    temporary=target.with_suffix('.partial.wav');sf.write(temporary,padded,sr,subtype='PCM_16');temporary.replace(target)
                if content_bound(cfg):profile['referenceSHA256']=hashlib.sha256(target.read_bytes()).hexdigest()
                warnings=list(quality.get('warnings',[]))
                if short:warnings.append('short-source-reference')
                profile.update(reference=str(target),referenceRanges=[[a,a+actual]],shortReference=short,mixedReference=bool(cue.get('mixedVoices',False)),referenceQuality=dict(quality,warnings=warnings),originalReferenceSeconds=actual,paddedSeconds=len(padded)/sr-actual,
                               paddingSeconds=round(len(padded)/sr-actual,3),paddingMethod=padding_method,paddingRange=padding_range)
                receipt=dict(source=str(source),sourceIndex=index,range=profile['referenceRanges'][0],sampleRate=sr,originalSeconds=actual,paddingSeconds=profile['paddingSeconds'],paddingMethod=padding_method,paddingRange=padding_range,silencePaddingSeconds=profile['paddingSeconds'] if padding_method=='silence' else 0.,speakerGrouped=False,visualAnalysis=False,method=policy_revision(cfg))
                if owned_window(cfg):receipt.update(windowRevision=cfg['voiceReferenceWindowRevision'],sourceSHA256=source_sha,cueID=cue.get('id'),cueRange=[cue['start'],cue['end']],usesSpeechClock=confirmed,referenceSHA256=hashlib.sha256(target.read_bytes()).hexdigest())
                if complete:
                    coverage=dict(measuredSpeechRange=[a,b],sourceFrameRange=[first,last],speechFrames=len(clip),paddingFrames=need,sampleRate=sr)
                    profile['completeSpeechCoverage']=coverage
                    receipt.update(coverage,completeSpeech=True)
                (folder/'source.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
            except (ValueError,OSError,RuntimeError) as error:
                profile['referenceIssue']=str(error)
                if not cfg.get('continueOnError',True):raise
            profiles.append(profile)
            assignments.append(dict(index=index,speakerId=ident,speakerNote='本句獨立原聲參考；未建立角色或共用聲線分組。',mixedVoices=bool(cue.get('mixedVoices',False)),previousSpeakerSimilarity=0,identityEvidence=dict(state='independent',reason='own-source-utterance; identity not compared')))
            emit('逐句聲音配對',f'已準備第 {index+1}/{len(cfg["cues"])} 句獨立原聲參考。',workID='independent-voice-mapping',workCompleted=index+1,workTotal=len(cfg['cues']))
    result=dict(revision=policy_revision(cfg),profiles=profiles,assignments=assignments,speakerGrouped=False,visualAnalysis=False)
    from worker import atomic_json
    import desktop_voice_guard as guard
    if guard.enabled(cfg):
        try:
            result['speakerCheck']=guard.analyze(cfg, profiles)
        except Exception as error:
            # Optional ONNX providers have runtime-specific exception classes.
            from track_control import UserSkipped
            if isinstance(error, UserSkipped):raise
            result['speakerCheck']=dict(status='unavailable',error=str(error)[:300])
    atomic_json(job/'independent-voices.json',result)


def assign(cfg,job,cues,emit):
    started=time.monotonic()
    import desktop_voice_guard as guard
    from dubbing import model_job
    from speakers import transcribe_profiles
    from model_catalog import folder,choice,selected
    root=Path(cfg['storage']);job=Path(job);source=Path(cfg['dialoguePath'])
    analysis=job/'japanese-analysis.json'
    text_hash=hashlib.sha256(analysis.read_bytes()).hexdigest() if analysis.exists() else ''
    identity=[policy_revision(cfg),cfg.get('productionMode','standard'),str(source),source.stat().st_size,source.stat().st_mtime_ns,cfg.get('referenceSpeechModel'),text_hash,[(c['start'],c['end'],c.get('speechStart'),c.get('speechEnd'),c.get('enabled',True),bool(c.get('captionOnly'))) for c in cues]]
    if owned_window(cfg):identity.append([WINDOW_REVISION,[bool(c.get('sourceClockUnconfirmed')) for c in cues]])
    revision=cfg.get('voiceReferenceWindowRevision')
    if revision in MEASURED_REVISIONS:
        identity.append([revision,[(c.get('sourceVoiceStart'),c.get('sourceVoiceEnd'),c.get('sourceClockFallback')) for c in cues]])
    if revision in SOURCE_WINDOW_REVISIONS:
        identity.append([(c.get('timingSource'),bool(c.get('subtitleContentOnlyGap'))) for c in cues])
    if own_voice_first(cfg):
        identity.append([cfg.get('ttsBackend'),cfg.get('drama3Model'),[(c.get('japanese'),bool(c.get('mixedVoices')) if guard.enabled(cfg) else c.get('mixedVoices')) for c in cues]])
    if cfg.get('sourceForcedAlignmentRevision'):
        identity.append([cfg['sourceForcedAlignmentRevision'],[c.get('sourceAlignedReference') for c in cues]])
    if content_bound(cfg):
        with source.open('rb') as stream:identity.append([IDENTITY_REVISION379,hashlib.file_digest(stream,'sha256').hexdigest()])
    if __import__('source_workflow').subtitle_content_only(cfg):identity.append(['subtitle-content-only',[bool(c.get('subtitleContentOnlyGap')) for c in cues]])
    if guard.enabled(cfg):
        identity.append([guard.REVISION, cfg.get('sourceLanguage'), [{k:c.get(k) for k in
            ('japanese','captionOnly','sourceClockFallback','sourceVoiceStart','sourceVoiceEnd','timingSource','id')} | {'eligible':guard.eligible(c),'actor':guard.actor(c)} for c in cues]])
    key=hashlib.sha256(json.dumps(identity).encode()).hexdigest();cache=job/'independent-voices.json'
    saved=json.loads(cache.read_text()) if cache.exists() else {}
    def intact(profile):
        reference=profile.get('reference')
        if not reference:return True
        path=Path(reference)
        if not path.is_file():return False
        expected=profile.get('referenceSHA256')
        return not expected or hashlib.sha256(path.read_bytes()).hexdigest()==expected
    reused=saved.get('key')==key and all(intact(p) for p in saved.get('profiles',[]))
    if not reused:
        model_job(cfg,'independent-voices',dict(desktopVoiceGuard=cfg.get('desktopVoiceGuard') if guard.enabled(cfg) else None,storage=str(root),job=str(job),audio=str(source),cues=cues,sourceLanguage=cfg.get('sourceLanguage','ja'),productionMode=cfg.get('productionMode','standard'),continueOnError=cfg.get('continueOnError',True),voiceReferencePaddingRevision=cfg.get('voiceReferencePaddingRevision'),voiceReferenceIdentityRevision=cfg.get('voiceReferenceIdentityRevision'),voiceReferenceWindowRevision=cfg.get('voiceReferenceWindowRevision'),ttsBackend=cfg.get('ttsBackend'),drama3Model=cfg.get('drama3Model')),emit)
        saved=json.loads(cache.read_text())
        speech=folder(root,choice(cfg.get('referenceSpeechModel') or selected(root,'referenceSpeech')))
        ready=[p for p in saved['profiles'] if p.get('reference')]
        # Attach the wording each cue already owns before any model runs. A job with
        # readable captions or a saved episode transcript owns nearly every line, so
        # the reference pass costs no inference at all for those lines.
        language=cfg.get('sourceLanguage','ja');owned=0
        for profile in ready:
            if profile.get('promptText','').strip():continue
            index=profile.get('sourceIndex')
            if not isinstance(index,int) or not 0<=index<len(cues):continue
            text=cue_wording(cues[index],profile,language,cfg.get('voiceReferenceWindowRevision'))
            if text:profile['promptText']=text;profile['transcriptSource']='cue-source-wording';owned+=1
        if ready:emit('角色參考',f'{len(ready)} 句獨立原聲參考：{owned} 句直接用返本句時段嘅原文，其餘 {len(ready)-owned} 句先需要逐句辨識。',.29)
        transcribe_profiles(dict(cfg,independentVoiceMapping=True),job,ready,speech,emit)
        if guard.enabled(cfg) and 'speakerCheck' in saved:guard.bind(saved,cues)
        saved['key']=key
        from worker import atomic_json
        atomic_json(cache,saved)
    for row in saved['assignments']:
        cue=cues[row['index']]
        cue.update({k:v for k,v in row.items() if k!='index'})
    cfg.update(voiceProfiles=saved['profiles'],defaultSpeaker='',independentVoiceMapping=True)
    result=dict(status='complete',requested='independent',actual='independent',analyzed=len(saved['profiles']),total=sum(c.get('enabled',True) for c in cues),shortReferences=sum(bool(p.get('shortReference')) for p in saved['profiles']),sceneToneReferences=sum(p.get('paddingMethod')=='scene-tone' for p in saved['profiles']),silencePaddedReferences=sum(p.get('paddingMethod')=='silence' for p in saved['profiles']),missingReferences=sum(not p.get('reference') or not p.get('promptText') for p in saved['profiles']),speakerGrouped=False,visualAnalysis=False,method=policy_revision(cfg),elapsedSeconds=round(time.monotonic()-started,3),cacheReused=reused)
    if guard.enabled(cfg):
        result['speakerCheck']=saved.get('speakerCheck',{})
        result['speakerGrouped']=bool(result['speakerCheck'].get('shared'))
        if reused:
            result['speakerCheck']=dict(result['speakerCheck'],modelCalls=0,seconds=0,cacheReused=True)
    cfg['roleAnalysisResult']=result
    from worker import atomic_json
    atomic_json(job/'voice-mapping.json',dict(result,profiles=saved['profiles']))
    # Lightweight compatibility feed for the live preview; these are per-line
    # references, never acoustic or visual character groups.
    atomic_json(job/'turn-voices.json',saved['profiles'])
    if guard.enabled(cfg):
        emit('逐句聲音配對',f"已準備 {len(saved['profiles'])} 句參考，共用聲線 {result['speakerCheck'].get('shared',0)} 句。",.29)
        return cues
    emit('逐句聲音配對',f'已準備 {len(saved["profiles"])} 句獨立參考；沒有聲紋分組或角色畫面分析。',.29)
    return cues
