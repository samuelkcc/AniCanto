"""Single-pass Cantonese direction. Never authorise a model call or replace audio here."""
import json
import re
from pathlib import Path

from primary_source import content

REVISION = "hk-dialogue-1"
DIRECTION = ("用香港人會講嘅繁體廣東話配音，語序自然，避免逐字照搬書面語。"
             "只譯本句。前後句只供判斷代詞、稱呼、問答同語氣，唔好抄入本句。"
             "保留每個分句、人物關係、否定、條件、數字同專名。沿用已確認譯名。"
             "照原文表達命令、反問、急切或懇求，無證據唔好加侮辱、人物或情節。"
             "按原聲時間用短句，字數只係參考。短答保持短，保留呼喊同未講完嘅句尾。"
             "沿用原文人稱。泛指某人用佢、嗰個人、嗰個傢伙，唔可以變成動物或粗口，唔好憑空貶低對方。每句獨立結束，未講完就留白，禁止接續下一句。例如「別擔心，我會回來的」可以講「唔使擔心，我會返嚟㗎」。只寫講出嚟嘅對白，唔好加旁白、動作或語氣標籤。")
SERIES = r"^(.{2,}?)[ ._\-–—]+(?:[sS][0-9]{1,2})?(?:[Ee][Pp]?|第)?[0-9]{1,4}(?:集|話)?$"
TERM = r"[一-鿿ァ-ヶー]{2,10}"
MARKED = r"[「『《]("+TERM+r")[」』》]"


def series(video):
    m = re.fullmatch(SERIES, Path(video).stem)
    return m[1].strip().casefold() if m else ""


def saved_terms(root, video, updates=None):
    key = series(video)
    if not key:
        return {}
    file = Path(root)/'confirmed-dialogue-terms.json'
    try:
        data = json.loads(file.read_text())
    except FileNotFoundError:
        data = {}
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or not isinstance(data.get(key, {}), dict):
        return {}
    terms = data.setdefault(key, {})
    if updates:
        from worker import atomic_json
        terms.update(updates)
        data[key] = dict(list(terms.items())[-256:])
        atomic_json(file, data)
    return data[key]


def confirmed(source, target):
    """Only explicit, standalone quoted terms. A short reply is not a glossary."""
    m = re.fullmatch(MARKED, source.strip())
    value = target.strip(' 「」『』《》!！。')
    return {m[1]: value} if m and re.fullmatch(TERM, value) else {}


def freeze(cfg, root=None, video=None):
    cfg['dialogueDraftRevision'] = REVISION
    cfg['confirmedSeriesTerms'] = saved_terms(root, video) if root and video else {}


def enabled(cfg, language='yue'):
    return language == 'yue' and cfg.get('dialogueDraftRevision') == REVISION


def terms_for(cfg, cues, index):
    source = content(cues[index])
    if cfg.get('keepOriginalNamePronunciation'):
        return {}
    terms = {}
    for other in reversed(cues[:index]):
        if other.get('preserveOriginalSpeech') or other.get('captionOnly') or other.get('sourcePolicyBlocked') or not other.get('enabled',True):
            continue
        other_source = content(other).strip()
        value = other.get('cantonese','') or ''
        if not value or not other_source or len(other_source)>16:
            continue
        for k,v in confirmed(other_source, value).items():
            if k in source:
                terms.setdefault(k,v)
        # Only carry a short call if its spelling is attested by a longer turn.
        name = other_source.strip('…。.！! ')
        spoken = value.strip('…。.！! ')
        if (name in source and len(name)<len(source) and re.fullmatch(TERM,name)
                and re.fullmatch(TERM,spoken) and re.search('[…！!.]',other_source)):
            terms.setdefault(name,spoken)
    terms.update({k:v for k,v in cfg.get('confirmedSeriesTerms',{}).items() if k in source})
    for rule in cfg.get('termRules',[]):
        if rule.get('locked',True) and not rule.get('preserveOriginal') and rule.get('source') and rule['source'] in source and rule.get('yue'):
            terms[rule['source']]=rule['yue']
    return terms


def style(text):
    if re.search('求求|拜託|拜托|お願い|頼む',text):return '懇求'
    if re.search('快點|快点|趕快|赶快|急い|早く',text):return '急切'
    if re.search('難道|难道|まさか',text):return '反問或驚訝，按語境決定'
    if re.search('[？?]|為什麼|为什么|なぜ|どうして',text):return '問句'
    if re.search('住手|やめろ|しろ|[!！]',text):return '按原句力度，唔加粗口'
    return '沿用原語氣'


def context_hint(text):
    # Do not expose an adjacent sentence to a model as a second source.
    hint = style(text)
    if re.search('你哋|你們|你们|お前ら|君たち',text):hint+='，對多人講'
    elif re.search('你|お前|あなた|君',text):hint+='，對對方講'
    if re.search('我們|我们|我哋|俺たち|私たち',text):hint+='，包括講者'
    if re.search('嗎|吗|か[。？?]?$|[？?]',text) and '問' not in hint:hint+='，問句'
    if re.search('[…]|[.]{2,}',text):hint+='，停頓'
    return hint


def attach(cfg, cues, index, row):
    cue = cues[index]
    if cue.get('captionOnly'):return
    context = []
    for j in range(max(0,index-2),min(len(cues),index+2)):
        other=cues[j]
        if (j==index or other.get('captionOnly') or other.get('sourcePolicyBlocked')
                or not other.get('enabled',True) or other.get('preserveOriginalSpeech')):continue
        gap=max(cue['start']-other['end'],other['start']-cue['end'])
        if gap<=8:
            context.append(dict(turn=j-index,hint=context_hint(content(other))))
    # Keep the source last.
    row['readOnlyTurns']=context
    row['matchedTerms']=terms_for(cfg,cues,index)
    row['deliveryHint']=style(content(cue))
    for field in ('subtitle','japanese'):
        if field in row:row[field]=row.pop(field)
    if cue.get('sourceClockUnconfirmed'):
        row['durationGuidance']['clockSource']='unconfirmed window estimate only'


def number_present(n, target):
    if re.search(r'(?<![0-9])'+n+r'(?![0-9])',target):return True
    if len(n)>2 or n.startswith('0') and len(n)>1:return False
    digits='零一二三四五六七八九'
    high,low=divmod(int(n),10)
    words=[digits[low]] if not high else [('' if high==1 else digits[high])+'十'+(digits[low] if low else '')]
    if high in (2,3):words.append(('廿' if high==2 else '卅')+(digits[low] if low else ''))
    edge=digits+'十百千萬億廿卅'
    return any(re.search(f'(?<![{edge}]){w}(?![{edge}])',target) for w in words)


def findings(source, target, terms):
    if not target.strip():return ['missing']
    flags=[]
    if re.search('[ぁ-ヿ]',target):flags.append('kana')
    if re.search('我們|他們|這個|為什麼|什麼|不要|並非|您|讓我|正在|已經是|儘管',target):flags.append('register')
    if re.search('不會|不会|不要|不能|沒有|没有|絕不|绝不|ない|ません|じゃねえ',source) and not re.search('唔|冇|無|咪|未|莫|別|不|休|點會|邊會',target):
        flags.append('negation')
    if any(not number_present(n,target) for n in re.findall('[0-9]+',source)):
        flags.append('number-reading')
    if re.search('隻|畜生|混蛋|仆街|蠢材|廢物|白痴|賤人',target) and not re.search('隻|只|匹|頭|头|犬|狗|貓|猫|獸|兽|畜|混蛋|笨|傻|白痴|蠢|廢|废|賤|贱|馬鹿|バカ|くそ|クソ',source):
        flags.append('tone')
    if any(v not in target for v in terms.values()):flags.append('term')
    a,b=(len(re.findall(r'\w',v)) for v in (source,target))
    clauses=lambda value:len([x for x in re.split('[。！？!?]+',value) if x.strip()])
    if (a>=8 and b*3<a) or (clauses(source)>clauses(target) and b*2<a):
        flags.append('possible-omission')
    if re.search(r'(.{3,}?)\1\1',target) and not re.search(r'(.{3,}?)\1\1',source):flags.append('repetition')
    return flags


def check(cfg,cues,index):
    cue=cues[index]
    if not enabled(cfg) or cue.get('captionOnly'):return
    cue['dialogueAdvisories']=findings(content(cue),cue.get('cantonese') or '',terms_for(cfg,cues,index))
