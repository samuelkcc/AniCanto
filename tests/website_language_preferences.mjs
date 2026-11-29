// Check website language selection and the consent expiry with isolated storage.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const code = fs.readFileSync('website/language-preferences.js', 'utf8');
const rootPage = fs.readFileSync('website/index.html', 'utf8');
const englishAlias = fs.readFileSync('website/en/index.html', 'utf8');
const redirect = englishAlias.match(/<script id="english-homepage-redirect">([\s\S]*?)<\/script>/)[1];
const locales = ['en', 'zh-Hant', 'zh-Hans', 'ja'];
const origin = 'https://anicanto.com';
const rememberKey = 'anicanto.website.remember-language.v1';
const sessionKey = 'anicanto.website.session-language';
const period = 180 * 24 * 60 * 60 * 1000;
function fixture({tags=['en'], path='/', query='', session, saved}={}) {
  const local = new Map(saved ? [[rememberKey, JSON.stringify(saved)]] : []);
  const tab = new Map(session ? [[sessionKey, session]] : []);
  const storage = map => ({getItem:key=>map.get(key)??null, setItem:(key,value)=>map.set(key,value), removeItem:key=>map.delete(key)});
  const input = {checked:false, addEventListener:(name,fn)=>input.change=fn};
  const context = {URL, Date, navigator:{languages:tags}, location:{href:origin+path+query, pathname:path},
    localStorage:storage(local), sessionStorage:storage(tab), window:{addEventListener(){}},
    document:{documentElement:{lang:'zh-Hant'}, querySelectorAll:selector=>selector==='[data-remember-language]'?[input]:[]}};
  vm.runInNewContext(code,context);
  return {api:context.window.AniCantoPreferences,local,tab,input};
}
let count=0;
for (const [tags,expected] of [
  [['zh-HK'],'zh-Hant'], [['zh-Hant-HK'],'zh-Hant'], [['zh-MO'],'zh-Hant'], [['yue-Hant'],'zh-Hant'],
  [['zh-TW'],'zh-Hant'], [['zh-Hant-TW'],'zh-Hant'], [['zh-Hant'],'zh-Hant'], [['zh'],'zh-Hant'],
  [['zh-CN'],'zh-Hans'], [['zh-Hans'],'zh-Hans'], [['zh-Hans-SG'],'zh-Hans'], [['zh-SG'],'zh-Hans'],
  [['en-US'],'en'], [['ja-JP'],'ja'], [['fr-FR','zh-TW'],'zh-Hant'], [['de-DE'],'en'],
  [['en-US','zh-TW'],'en'], [['zh-TW','en-US'],'zh-Hant']
]) { assert.equal(fixture({tags}).api.resolveLanguage(),expected);count++; }
for (const language of ['zh-HK', ...locales]) {
  const expected = language === 'zh-HK' ? 'zh-Hant' : language;
  assert.equal(fixture({path:'/'+language+'/'}).api.resolveLanguage(),expected);
  assert.equal(fixture({path:'/ja/',query:'?lang='+language,session:'en'}).api.resolveLanguage(),expected);
  assert.equal(fixture({session:language}).api.resolveLanguage(),expected);
  count+=3;
}
const consentedAt=Date.now()-1000, expiresAt=consentedAt+period;
let f=fixture({saved:{version:1,language:'zh-HK',consentedAt,expiresAt}});
f.api.setLanguage('zh-Hant');
assert.deepEqual(JSON.parse(f.local.get(rememberKey)),{version:1,language:'zh-Hant',consentedAt,expiresAt});count++;
f=fixture();f.api.setLanguage('zh-Hant');assert.equal(f.local.has(rememberKey),false);count++;
f.input.checked=true;f.input.change();assert.equal(JSON.parse(f.local.get(rememberKey)).language,'zh-Hant');count++;
f.input.checked=false;f.input.change();assert.equal(f.local.has(rememberKey),false);count++;
f=fixture({saved:{version:1,language:'zh-Hant',consentedAt:Date.now()-period-1000,expiresAt:Date.now()-1000}});
assert.equal(f.api.resolveLanguage(),'en');assert.equal(f.local.has(rememberKey),false);count++;

for (const [search,hash] of [['',''],['?ref=example','#watch'],['?lang=zh-HK','#interfaces']]) {
  const routes=[];
  vm.runInNewContext(redirect,{location:{search,hash,replace:route=>routes.push(route)}});
  assert.deepEqual(routes,['/'+search+hash]);count++;
}

const sitemap = fs.readFileSync('website/sitemap.xml','utf8');
const homepagePath = locale=>locale==='en'?'/':`/${locale}/`;
for (const locale of locales) {
  const path=homepagePath(locale);
  const page=locale==='en'?rootPage:fs.readFileSync(`website/${locale}/index.html`,'utf8');
  assert.ok(page.includes(`<html lang="${locale}">`));
  assert.deepEqual([...page.matchAll(/rel="canonical" href="([^"]+)"/g)].map(match=>match[1]),[origin+path]);
  assert.ok(page.includes(`<link rel="alternate" hreflang="x-default" href="${origin}/">`));
  assert.equal([...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].filter(match=>match[1]===origin+path).length,1);
  for (const language of locales) {
    const target=homepagePath(language);
    assert.ok(page.includes(`<link rel="alternate" hreflang="${language}" href="${origin}${target}">`));
    assert.ok(page.includes(`<a href="${target}" data-site-language="${language}"`));
  }
  count++;
}
assert.ok(rootPage.includes('src="/script.js?'));count++;
assert.ok(englishAlias.includes(`<link rel="canonical" href="${origin}/">`));
assert.ok(englishAlias.includes('<meta http-equiv="refresh" content="0; url=/">'));
assert.ok(!sitemap.includes(`<loc>${origin}/en/</loc>`));count++;
console.log(JSON.stringify({passed:true,cases:count}));
