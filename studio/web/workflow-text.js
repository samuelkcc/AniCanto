import {WORKFLOW} from './assets/workflow-localization.js';
const cjk=/[\u3400-\u9fff]/u;
const mixText={
 '原聲表演混音':{'zh-CN':'正在混合原声',ja:'原音のミックス中'},
 '原聲表演待覆核':{'zh-CN':'原声混音需复核',ja:'原音ミックスの確認が必要'},
 '原聲表演未能混入；保留已完成配音並繼續匯出。':{
  'zh-CN':'部分原声未能混入。已保留完成的配音并继续导出。',
  ja:'一部の原音をミックスできませんでした。完成した吹き替えを保持して書き出しを続けます。'
 }
};
export function workerText(text,language,stage=false){
 text=String(text||'');if(language==='zh-HK')return text;
 if(mixText[text]?.[language])return mixText[text][language];
 if(Object.hasOwn(WORKFLOW.exact,text))return WORKFLOW.exact[text];
 if(!cjk.test(text))return text;
 const track=text.match(/^音軌 (\d+)\/(\d+) · ([^·]+) · ([^·]+) · (.*)$/u);
 if(track)return `Audio track ${track[1]}/${track[2]} · ${workerText(track[3].trim(),language)} · ${track[4].trim()} · ${workerText(track[5],language)}`;
 for(const [pattern,replacement] of WORKFLOW.patterns){
  const re=new RegExp(pattern,'u');if(!re.test(text))continue;
  const value=text.replace(re,replacement);
  if(!cjk.test(value))return value;
  if(value.includes(' · ')){const parts=value.split(' · ').map(p=>workerText(p,language));if(parts.every(p=>!p.startsWith('Worker diagnostic')))return parts.join(' · ');}
  break;
 }
 if(text.includes(' · ')){const parts=text.split(' · ').map(p=>workerText(p,language));if(parts.every(p=>!p.startsWith('Worker diagnostic')))return parts.join(' · ');}
 return stage?'Processing':'Worker diagnostic received; see Detailed process log for the original text.';
}
export function projectWarning(text,language){
 text=String(text||'');
 if(language==='zh-HK')return text;
 if(language==='zh-CN')return '转换需要检查。请打开校对报告查看原因，并在终端查看详细记录。';
 if(language==='ja')return '変換結果の確認が必要です。校正レポートで原因を、ターミナルで詳細ログを確認してください。';
 if(!cjk.test(text))return text;
 if(text.includes('人聲分離超過進度等待上限'))return 'Voice separation stopped because it made no new progress. See the detailed process log.';
 const rows=[...String(text).matchAll(/對白覆蓋：([^·\n]+) · ([^—\n]+) — 有錄音 (\d+)\/(\d+)；缺聲 (\d+)/gu)];
 if(rows.length)return rows.map(m=>`${workerText(m[1].trim(),language)} · ${m[2].trim()} — recorded ${m[3]}/${m[4]}, missing ${m[5]}.`).join(' ')+' Open Review report for affected lines and recovery status.';
 return 'Dubbing needs attention. Open Review report for affected lines and recovery status.';
}
