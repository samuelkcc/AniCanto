"""Shared contextual Cantonese examples for the first draft, not a retry loop."""
import json,re
from pathlib import Path
from functools import lru_cache
LEGACY_REVISION='hong-kong-contextual-260'
EXPANDED_REVISION='hong-kong-contextual-377'
SOURCE_REVISION='hong-kong-contextual-415'
REVISION='hong-kong-contextual-425'
COMPACT_REVISION='hong-kong-compact-source-wording-518'
WEATHER = (('下大雨','落大雨'),('下小雨','落細雨'),('下細雨','落細雨'),('下细雨','落細雨'),
           ('下著雨','落緊雨'),('下着雨','落緊雨'),('下雨','落雨'))
JAPANESE_RAIN = ('雨が降','雨降','雨がふ','雨が止','雨がやん','雨がやむ')
QUOTATION = re.compile(r'[《》〈〉「」『』【】"“”]')
COMPACT_HINTS = {
 'zh': ((('下大雨','下暴雨'),'講雨勢可用落大雨'),(tuple(term[0] for term in WEATHER),'講天氣用落雨，保留雨勢'),
        (('住手',),'制止手上動作用停手，保留否定'),(('沒聽見','没听见','聽不見','听不见'),'聽唔到聲用聽唔到'),
        (('剛才','刚才','剛剛','刚刚'),'啱啱發生嘅事可用頭先'),(('進去','进去'),'移動入去可用入去'),
        (('喝酒',),'飲用酒精飲品用飲酒'),(('再也不會','再也不会'),'往後唔會再發生可用以後都唔會'),
        (('無法','无法','不能'),'按語意用唔到或唔可以'),(('嗎','吗'),'問句按語氣用係咪、有冇或咩')),
 'ja': ((JAPANESE_RAIN,'講天氣用落雨，保留雨勢同開始或停止'),(('さっき','ついさっき','先程'),'啱啱發生嘅事可用頭先'),
        (('聞こえな','聞こえませ'),'聽唔到聲用聽唔到'),(('酒を飲','酒飲'),'飲用酒精飲品用飲酒')),
}


def compact(cfg):
 return cfg.get('compactCantoneseRevision')==COMPACT_REVISION


def compact_hints(cfg,source,language):
 if not compact(cfg) or QUOTATION.search(source):return []
 return [hint for triggers,hint in COMPACT_HINTS.get('zh' if language=='yue' else language,())
         if any(term in source for term in triggers)][:2]


def source_weather(cfg,text,source,language):
 if not compact(cfg) or not isinstance(text,str) or QUOTATION.search(source+text) or '雨量' in source+text:return text
 evidence=JAPANESE_RAIN if language=='ja' else tuple(row[0] for row in WEATHER) if language in ('yue','zh') else ()
 if not any(word in source for word in evidence):return text
 protected=tuple(term.get('yue','') for term in cfg.get('termRules',[]) if term.get('yue'))
 if any(name in text and any(before in name for before,_ in WEATHER) for name in protected):return text
 for before,after in WEATHER:text=text.replace(before,after)
 return text
@lru_cache(maxsize=1)
def rules():return json.loads(Path(__file__).with_name('hk-spoken-style.json').read_text())
def enabled(cfg):return cfg.get('hongKongStyleRevision') in (REVISION,SOURCE_REVISION,EXPANDED_REVISION,LEGACY_REVISION)
def instruction(cfg,language='yue'):
 if language!='yue' or not enabled(cfg):return ''
 if compact(cfg):return ' Use each row’s Cantonese wording hints only for phrasing. Keep names, meaning, negation, intensity and tone.'
 return ' HONG KONG CONTEXTUAL WORDING: '+json.dumps(rules(),ensure_ascii=False,separators=(',',':'))+(' Each row may include spokenStyleExamples. Use only that row’s matched examples for Cantonese grammar, never their names or facts. Preserve every clause, relationship, negation, condition and question. Do not perform word substitution or add particles mechanically.' if cfg.get('hongKongStyleRevision') in (REVISION,SOURCE_REVISION,EXPANDED_REVISION) else '')
def normalize(cfg,text):
 if not enabled(cfg):return text
 # Only complete, unambiguous fixed speech phrases. Ambiguous 搞不好 is
 # resolved by the existing first-draft model, never by a global replacement.
 spans=[m.span() for m in re.finditer(r'「[^」]*」|『[^』]*』|“[^”]*”|"[^"]*"',text)]
 for term in cfg.get('termRules',[]):
  for field in ('source','yue'):
   name=term.get(field,'')
   if name:spans.extend(m.span() for m in re.finditer(re.escape(name),text))
 replacements=[]
 for source,target in rules()['safePhraseRewrites'].items():
  for match in re.finditer(re.escape(source),text):
   if not any(match.start()<b and match.end()>a for a,b in spans):replacements.append((match.start(),match.end(),target))
 for a,b,target in sorted(replacements,reverse=True):text=text[:a]+target+text[b:]
 return text


@lru_cache(maxsize=2)
def style_memory(revision=EXPANDED_REVISION):
 name='hk-spoken-source-425.json' if revision==REVISION else 'hk-spoken-source-415.json' if revision==SOURCE_REVISION else 'hk-spoken-retrieval-377.json'
 return json.loads(Path(__file__).with_name(name).read_text())

@lru_cache(maxsize=1)
def traditional_lookup():
 try:
  from opencc import OpenCC
  return OpenCC('s2t')
 except ImportError:return None

def retrieve(cfg,source,language='yue',source_language=None):
 """Return at most three primary-source examples. Preserve frozen legacy selection."""
 revision=cfg.get('hongKongStyleRevision')
 if language!='yue' or revision not in (REVISION,SOURCE_REVISION,EXPANDED_REVISION):return []
 import unicodedata
 converter=traditional_lookup()
 def key(text):
  value=unicodedata.normalize('NFKC',text).lower()
  return converter.convert(value) if converter else value
 source=key(str(source));matched=[]
 for index,row in enumerate(style_memory(revision)['entries']):
  scores=[sum(len(key(term)) for term in group) for group in row['matchesAny'] if group and all(key(term) in source for term in group)]
  if revision in (REVISION,SOURCE_REVISION):
   for trigger in row.get('sourceTriggers',{}).get(source_language,[]):
    token=key(trigger)
    if (re.search(r'\b'+re.escape(token)+r'\b',source) if source_language=='en' else token in source):scores.append(len(token))
  if scores:matched.append((max(scores),index,row))
 matched.sort(key=lambda row:(-row[0],row[1]));selected=[];seen=set()
 for _,_,row in matched:
  identity=(key(row['written']),key(row['spoken']))
  if revision in (REVISION,SOURCE_REVISION) and identity in seen:continue
  seen.add(identity);selected.append(dict(id=row['id'],written=row['written'],spoken=row['spoken'],usage=row.get('usage','')))
  if len(selected)==3:break
 return selected
