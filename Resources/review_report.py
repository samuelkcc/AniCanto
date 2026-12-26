"""Read-only review projection across parent and current child tracks.

An empty issue file is not a completed quality check. No inference is launched
and historical failures are not silently certified repaired by this projection.
"""
import hashlib,json
from pathlib import Path


def read(path,default):
    try:
        value=json.loads(Path(path).read_text());return value if isinstance(value,type(default)) else default
    except (OSError,ValueError):return default


def archived_recordings(folder):
    """Expose immutable rejected WAVs from this track and its retry jobs."""
    rows=[]
    for manifest in folder.rglob('recording-history/*/take.json'):
        relative=manifest.relative_to(folder)
        if relative.parts[0]=='tracks' or manifest.parent.parent.name!='recording-history':continue
        record=read(manifest,{})
        if type(record.get('index')) is not int or record.get('status')!='rejected':continue
        audio=manifest.parent/'audio.wav'
        if not audio.is_file():continue
        rows.append(dict(index=record['index'],language=record.get('language'),action='retained-rejected-recording',status='not-verified',engine=record.get('engine'),candidateAudio=str(audio),check=record.get('generation',{}).get('speechCheck',{}),reason=record.get('reason',''),recordedAt=record.get('created',0)))
    return rows


def project(root,review,row):
    root=Path(root).resolve();bound=__import__('update_plan').family(root);cfg=review.get('config',{});cues=review.get('cues',[])
    active=row.get('status')=='running';items={};resolved={};contexts={}
    milestones=read(root/'production-progress.json',{}).get('milestones',[])
    phase=next((x.get('id') for x in milestones if x.get('state')=='running'),None)
    def insert(value,engine=None,language=None,status='unresolved',origin=''):
        index=value.get('index')
        if type(index) is not int or index<1:return
        e=value.get('engine') or engine or cfg.get('ttsBackend','');lang=value.get('language') or language or cfg.get('targetLanguage','yue')
        key=f'{lang}:{e}:{index}';cue=cues[index-1] if index<=len(cues) else {}
        # Deliberately untranslated subtitle gaps/continuations are source
        # evidence, not failed TTS. Keep actual clock/allocation concerns.
        if cue.get('subtitleContentOnlyGap') and value.get('kind')=='subtitle-allocation-unconfirmed' and not cue.get('sourceAllocationReview'):return
        preserved=cue.get('preserveOriginalSpeech') and cue.get('originalSpeechReason') in ('subtitle-content-only-gap','subtitle-continuation')
        if preserved and (value.get('kind') in ('missing-script','normal-unresolved','preview-original-fallback','failed-voice-choice') or value.get('reason')=='missing-script'):
            if cue.get('sourceAllocationReview'):value=dict(value,kind='subtitle-allocation-unconfirmed');status='source-review'
            elif cue.get('sourceClockUnconfirmed'):value=dict(value,kind='source-clock-unconfirmed');status='source-review'
            else:return
        target=resolved if status=='repaired' else items
        item=target.setdefault(key,dict(id=hashlib.sha256(key.encode()).hexdigest()[:20],index=index,engine=e,language=lang,start=value.get('start',cue.get('start')),end=value.get('end',cue.get('end')),kind=value.get('kind') or value.get('reason') or 'verification-unresolved',status=status,evidence=[],attempts=[]))
        item['evidence'].append(dict(file=origin,**value));item['text']=cue.get(__import__('output_language').field(lang),'')
        if value.get('kind')=='caption-gap-source-unconfirmed':item['message']=__import__('caption_gap445').MESSAGE
        if value.get('kind') in ('timing-overrun','targeted-language-or-integrity','reference-blocked','missing-script','name-term-mismatch'):item['kind']=value['kind']
        if status=='repairing':item['status']='repairing'
    for index,cue in enumerate(cues,1):
        if cue.get('sourcePrimaryFallback'):
            insert(dict(index=index,language=(cfg.get('dubLanguages') or [cfg.get('targetLanguage','yue')])[0],kind='source-primary-fallback',message='The selected primary source had no readable content here. The auxiliary source supplied this line; compare the recording and source text.'),origin='source-policy.json')
        if cue.get('sourcePolicyBlocked') or cue.get('sourceAllocationReview'):
            gap_issue=__import__('caption_gap445').display_issue(cue)
            insert(dict(index=index,language=(cfg.get('dubLanguages') or [cfg.get('targetLanguage','yue')])[0],kind='caption-gap-source-unconfirmed' if gap_issue else 'subtitle-allocation-unconfirmed',message=gap_issue or 'Source subtitles were read. The split between spoken turns needs review; inspect the source caption and recording before regenerating.'),origin='source-policy.json')
        if cue.get('sourceClockUnconfirmed') or 0<cue.get('end',0)-cue.get('start',0)<.12:
            insert(dict(index=index,language=(cfg.get('dubLanguages') or [cfg.get('targetLanguage','yue')])[0],kind='source-clock-unconfirmed',message='Source word timing could not be confirmed. Compare the original audio; preservation and current delivery are shown separately.'),origin='source-timing-review.json')
    # Explicit current-track records avoid merging every obsolete render hash.
    folders={root};progress=read(root/'track-progress.json',{}).get('tracks',[])
    for t in progress:
        p=Path(t.get('folder','')).resolve()
        if p.is_dir() and p.is_relative_to(bound):folders.add(p)
    if cfg.get('_retainedTracks'):
        from update_plan import retained
        for folder,_,_ in retained(cfg,root).values():folders.add(folder)
    report=read(root/'report.json',{})
    if len(folders)==1:
        for t in report.get('tracks',[]):
            p=Path(t.get('report','')).resolve().parent
            if p.is_dir() and p.is_relative_to(bound):folders.add(p)
    coverage_tracks=[]
    for folder in sorted(folders):
        local_review=review if folder==root else read(folder/'review.json',{});local=local_review.get('config',{})
        if not (folder/'timing.json').is_file():continue
        coverage_tracks.append(dict(folder=folder,engine=local.get('ttsBackend',cfg.get('ttsBackend','')),language=local.get('targetLanguage','yue'),review=local_review))
    coverage_tracks=list({(t['language'],t['engine']):t for t in coverage_tracks}.values())
    from review_classification import AudioEvidence
    audio_evidence=AudioEvidence(root,bound)
    coverage=__import__('dialogue_delivery').audit(coverage_tracks,health=audio_evidence.healthy) if coverage_tracks else read(root/'dialogue-delivery-audit.json',{})
    for track in coverage.get('tracks',[]):
        for v in track.get('rows',[]):
            if not v.get('available'):insert(dict(v,kind=v.get('reason')), track.get('engine'),track.get('language'),'awaiting-recheck' if active else 'unresolved','dialogue-delivery-audit.json')
    for folder in sorted(folders):
        local_review=review if folder==root else read(folder/'review.json',{});local=local_review.get('config',{});engine=local.get('ttsBackend',cfg.get('ttsBackend'));language=local.get('targetLanguage','yue')
        contexts[(language,engine)]=(folder,local_review)
        origin=str(folder.relative_to(bound))
        for v in read(folder/'segment-issues.json',[]):insert(v,engine,language,origin=origin+'/segment-issues.json')
        for v in read(folder/'resolved-segment-issues.json',[]):insert(v,engine,language,'repaired',origin+'/resolved-segment-issues.json')
        for v in read(folder/'timing.json',[]):
            if v.get('originalFallback'):insert(dict(v,kind='preview-original-fallback'),engine,language,origin=origin+'/timing.json')
        for evidence in read(folder/'desktop-listening.json',{}).get('rows',[]):
            if evidence.get('reason') or evidence.get('asrAdvisory'):
                insert(dict(evidence,kind='targeted-language-or-integrity',
                            heard=evidence.get('asr',{}).get('heard',''),needsReview=True),
                       engine,language,'language-unconfirmed' if not evidence.get('reason') else 'unresolved',
                       origin+'/desktop-listening.json')
        checks=read(folder/'normal-checks.json',{})
        for v in read(folder/'failed-voice-choices.json',{}).get('decisions',[]):
            insert(dict(v,kind='failed-voice-choice'),engine,language,origin=origin+'/failed-voice-choices.json')
        for v in checks.get('repairs',[]):
            # v3/v4 persist every audible take to support resume. This is not
            # an instruction to present every uninspected recording as broken.
            evidence=v.get('check') or {}
            no_op=v.get('reason')=='uncertain-or-usable' and not v.get('attempts') and not v.get('repaired') and v.get('index') not in checks.get('unresolved',[])
            if no_op and not any(evidence.get(k) for k in ('contentFailure','languageFailure','requiresReview','requiresLanguageReview','needsReview','requiresTimingReview')):continue
            insert(dict(v,kind='targeted-language-or-integrity'),engine,language,'repaired' if v.get('repaired') else 'repairing' if active else 'unresolved',origin+'/normal-checks.json')
        for v in checks.get('advisories',[]):
            insert(dict(v,kind='first-audible-take-retained'),engine,language,'language-unconfirmed',origin+'/normal-checks.json')
        for index in checks.get('nameLanguageUnconfirmed',[]):insert(dict(index=index,kind='name-language-unconfirmed'),engine,language,'language-unconfirmed',origin+'/normal-checks.json')
        for index in checks.get('unresolved',[]):insert(dict(index=index,kind='targeted-language-or-integrity'),engine,language,origin=origin+'/normal-checks.json')
        placement=read(folder/'natural-placement.json',{})
        for v in placement.get('rows',[]):
            measured=v.get('seconds');limit=v.get('deadline',0)-v.get('start',0) if isinstance(v.get('deadline'),(int,float)) and isinstance(v.get('start'),(int,float)) else None
            # Match the measured delivery margin; decimal subtraction alone
            # (2.7 > 2.699999999999) must never manufacture an overrun notice.
            if measured is not None and not v.get('fit') and (limit is None or measured>limit+.005):insert(dict(v,kind='timing-overrun'),engine,language,'repairing' if active else 'unresolved',origin+'/natural-placement.json')
        for v in read(folder/'target-reference-recovery.json',{}).values():
            fit=next((p.get('fit') for p in placement.get('rows',[]) if p.get('index')==v.get('index')),False)
            status='repaired' if v.get('status')=='adopted' and fit else 'repairing' if active and v.get('status') in ('reserved','generating','generated') else 'unresolved'
            insert(dict(v,kind='target-reference-recovery',voiceSimilarityMayDiffer=True),engine,language,status,origin+'/target-reference-recovery.json')
        director=read(folder/'automatic-recovery.json',{})
        for v in director.get('rows',{}).values():
            if not v.get('attempts'):continue
            fit=next((p.get('fit') for p in placement.get('rows',[]) if p.get('index')==v.get('index')),False)
            status='repaired' if v.get('selectedVerified') and fit and v.get('index') not in checks.get('unresolved',[]) else 'repairing' if active and v['attempts'][-1].get('status') in ('reserved','generating','generated') else 'unresolved'
            insert(dict(index=v.get('index'),kind='automatic-recovery',attempts=v['attempts']),engine,language,status,origin+'/automatic-recovery.json')
            target=resolved if status=='repaired' else items;key=f"{language}:{engine}:{v.get('index')}"
            if key in target:target[key]['attempts']=v['attempts']
    from performance_review import project as performance_projection
    performance=performance_projection(__import__('update_plan').family(root),folders,cfg)
    for folder in sorted(folders):
        local=read(folder/'review.json',{}).get('config',{})
        for term_issue in read(folder/'terminology-report.json',{}).get('issues',[]):
            insert(term_issue,local.get('ttsBackend',cfg.get('ttsBackend')),term_issue.get('language'),origin=str(folder.relative_to(bound))+'/terminology-report.json')
    from review_diagnostics import enrich
    facts={}
    for item in list(items.values())+list(resolved.values()):
        folder,local_review=contexts.get((item['language'],item['engine']),(root,review))
        local_cfg=local_review.get('config') or cfg
        local_cues=local_review.get('cues') or cues
        cue=next((c for n,c in enumerate(local_cues) if c.get('reviewIndex',n)+1==item['index']),{})
        if folder not in facts:
            facts[folder]=dict(placement=read(folder/'natural-placement.json',{}).get('rows',[]),checks=read(folder/'normal-checks.json',{}),director=list(read(folder/'automatic-recovery.json',{}).get('rows',{}).values()),target=list(read(folder/'target-reference-recovery.json',{}).values()),natural=read(folder/'natural-repair.json',{}).get('candidates',[]),finishing=read(folder/'natural-finishing.json',{}).get('operations',[]),alternate=list(read(folder/'alternate-engine-recovery.json',{}).values()),archived=archived_recordings(folder))
        evidence=facts[folder]
        placement=next((p for p in evidence['placement'] if p.get('index')==item['index']),{})
        checks=evidence['checks']
        director=next((v for v in evidence['director'] if v.get('index')==item['index']),{})
        target=next((v for v in evidence['target'] if v.get('index')==item['index']),None)
        if target:director=dict(director,selectedAudio=target.get('selectedAudio') or target.get('audio') if target.get('status') in ('adopted','selected-unverified') else director.get('selectedAudio'),attempts=(director.get('attempts') or [])+[dict(target,candidateAudio=target.get('selectedAudio') or target.get('audio'))])
        earlier=[]
        for record in checks.get('repairs',[])+checks.get('advisories',[]):
            if record.get('index')==item['index']:
                if record.get('originalAudio'):
                    earlier.append(dict(action='initial-voice-attempt',status='retained' if record.get('retainedFirstTake') else 'not-verified',candidateAudio=record['originalAudio'],check=record.get('originalCheck') or record.get('check',{})))
                earlier.extend(dict(a,action='retry-clauses',status='adopted' if a.get('repaired') else 'not-verified',check=a.get('candidateCheck',{})) for a in record.get('attempts',[]) if isinstance(a,dict))
        earlier.extend(dict(a,action='adapt-source',status='adopted' if a.get('adopted') else 'not-verified',candidateSeconds=a.get('seconds'),check=a.get('languageCheck',{})) for a in evidence['natural'] if a.get('index')==item['index'])
        earlier.extend(a for a in evidence['finishing'] if a.get('index')==item['index'])
        earlier.extend(dict(a,candidateAudio=a.get('selectedAudio') or a.get('audio')) for a in evidence['alternate'] if a.get('index')==item['index'])
        earlier.extend(a for a in evidence['archived'] if a['index']==item['index'] and a.get('language')==item['language'])
        if earlier:director=dict(director,attempts=earlier+(director.get('attempts') or []))
        enrich(item,cue,local_cfg,folder,placement,checks,director,active,phase)
    # A verified, delivered target-language fallback resolves missing language,
    # while preserving the explicit loss-of-character-voice notice. Old failed
    # actor attempts must not override this final outcome in the pending count.
    for key,item in list(items.items()):
        folder,local_review=contexts.get((item['language'],item['engine']),(root,review))
        evidence=facts.get(folder,{})
        target=next((v for v in evidence.get('target',[]) if v.get('index')==item['index'] and v.get('status')=='adopted'),None)
        timing=next((v for v in read(folder/'timing.json',[]) if v.get('index')==item['index']),{})
        final_check_pending=item['index'] in evidence.get('checks',{}).get('unresolved',[])
        if target and not final_check_pending and timing.get('renderedAudio') and not timing.get('skipped') and not timing.get('originalFallback') and not timing.get('needsReview') and not timing.get('requiresTimingReview'):
            item.update(status='voice-fallback',kind='target-reference-recovery')
    # An explicit choice changes the plan, never turns an AI defect into a pass.
    draft=read(root/'editor-draft-studio.json',{})
    for segment in draft.get('segments',[]):
        for key,decision in segment.get('reviewDecisions',{}).items():
            lang,engine=key.split(':',1) if ':' in key else ('','')
            for n in segment.get('sources',[]):
                item=items.get(f'{lang}:{engine}:{n+1}')
                if item:item.update(status='user-choice-saved',userDecision=decision)
    for track in coverage.get('tracks',[]):
        for record in track.get('rows',[]):
            if record.get('reason') not in ('generation-input','source-clock-target-missing'):continue
            key=f"{track['language']}:{track['engine']}:{record['index']}"
            if key in items:items[key]['kind']=record['reason']
    # A listening/alignment advisory is not permission to regenerate a line.
    # Delivery coverage and explicit content-failure evidence remain separate.
    for item in items.values():
        folder,local_review=contexts.get((item['language'],item['engine']),(root,review))
        local_cues=local_review.get('cues') or cues
        cue=next((c for n,c in enumerate(local_cues) if c.get('reviewIndex',n)+1==item['index']),{})
        missing=any(t.get('engine')==item['engine'] and t.get('language','yue')==item['language'] and any(r.get('index')==item['index'] and r.get('available') is False for r in t.get('rows',[])) for t in coverage.get('tracks',[]))
        explicit=item['index'] in __import__('delivery_policy').confirmed_indices(local_review.get('config',cfg),folder)
        required=bool(cue.get('enabled',True) and (not cue.get('preserveOriginalSpeech') or __import__('target_delivery').required_clock(cue)))
        physical=item['kind'] in ('generation-input','source-clock-target-missing','missing-script','missing-audio','fast-generation-failed','tts-generation','reference-blocked')
        item['repairEligible']=bool(required and (missing or explicit or physical))
        item['reviewLevel']='delivery' if item['repairEligible'] else 'advisory'
    summary=dict(processing=active,pending=sum(x['status']!='voice-fallback' for x in items.values()),voiceFallbacks=sum(x['status']=='voice-fallback' for x in items.values()),repairing=sum(x['status']=='repairing' for x in items.values()),repaired=len(resolved),userChoices=sum(x['status']=='user-choice-saved' for x in items.values()),qualityChecked=not active and report.get('qualityStatus')=='automatic-checks-passed',hasReport=bool(report or coverage or items or resolved))
    summary.update(repairEligible=sum(x['repairEligible'] for x in items.values()),advisory=sum(not x['repairEligible'] for x in items.values()))
    if not items and row.get('status')=='attention':summary['projectProblem']=(row.get('lastError') or {}).get('message') or row.get('message') or 'The last attempt needs attention; no line-level verdict is available yet.'
    from review_notices import project as notice_projection
    notices=notice_projection(root)
    preserved=[dict(index=n+1,start=c['start'],end=c['end'],reason=c.get('originalSpeechReason')) for n,c in enumerate(cues) if c.get('preserveOriginalSpeech') and c.get('originalSpeechReason') in ('confirmed-source-song','confirmed-nonlexical-performance')]
    summary.update(workflowNotices=len(notices),preservedPerformances=len(preserved))
    result=dict(deliveryCoverage=coverage,workflowNotices=notices,preservedPerformances=preserved,performance=performance,issues=sorted(items.values(),key=lambda x:(x['index'],x['language'],x['engine'])),resolvedIssues=sorted(resolved.values(),key=lambda x:(x['index'],x['language'])),reviewState=summary)
    return __import__('review_classification').project(root,result,review,row,audio_evidence,contexts)
