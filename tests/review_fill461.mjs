import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {reviewPage} from '../studio/web/review-page.js';
import {translate} from '../studio/web/i18n.js';

const dir=process.argv[2];
const load=file=>JSON.parse(readFileSync(dir+'/'+file,'utf8'));
const snapshot=dir ? {...load('checked-job.json'),review:load('job/review.json')} : {
 review:{config:{selectedEngines:['drama3'],dubLanguages:['yue']},cues:[{start:0,end:2,cantonese:'早晨'}]},
 reportRows:[{index:1,language:'yue',engine:'drama3',reportGroup:'reportAdvisory',genericVoiceUsed:true}],
 issues:[],reviewState:{reportCounts:{reportAdvisory:1}}
};
for(const language of ['en','zh-HK','zh-CN','ja']){
 const t=s=>translate(s,language);
 const label=t('Generic voice used');
 if(language!=='en')assert.notEqual(label,'Generic voice used');
 const render=()=>reviewPage({snapshot,t,language,button:()=>'',engineName:s=>s,active:false,sourceLanguage:'ja',filter:'reportAdvisory'});
 const n=snapshot.review.cues.length;
 assert.equal(render().split(label).length-1,n,language);
 snapshot.reportRows[0].genericVoiceUsed=false;
 assert.equal(render().split(label).length-1,n-1,language);
 snapshot.reportRows[0].genericVoiceUsed=true;
 console.log(language,n,label);
}
