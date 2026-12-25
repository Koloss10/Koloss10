import fs from 'node:fs';
import { execFileSync } from 'node:child_process';

const html=fs.readFileSync(new URL('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html',import.meta.url),'utf8');
const server=fs.readFileSync(new URL('./server.mjs',import.meta.url),'utf8');
const launcher=fs.readFileSync(new URL('./launcher.mjs',import.meta.url),'utf8');
const starter=fs.readFileSync(new URL('./start.bat',import.meta.url),'utf8');
const checks=[];
const push=(name,ok,detail='')=>checks.push({name,ok:Boolean(ok),detail});
const exchange=[['binance','Binance'],['kucoin','KuCoin'],['htx','HTX'],['bitget','Bitget'],['okx','OKX']];
for(const [k,n] of exchange) push(`exchange theme ${n}`,new RegExp(`${k}:\{n:'${n}'`).test(html),k);
const legacy=[['dark','Темна'],['gray','Сіра'],['term','Термінал'],['navy','Navy'],['amber','Amber'],['light','Світла'],['contrast','Контраст'],['ocean','Океан']];
for(const [k,n] of legacy) push(`legacy theme restored ${n}`,new RegExp(`${k}:\{n:'${n}'`).test(html),k);
push('auto dark mapping',html.includes("theme==='auto'?(sysDark?'binance':'light'):theme"),'dark=Binance, light=Світла');
push('theme-specific active foreground',html.includes("color:theme===k?(v.onAcc||'#fff'):v.text"),'onAcc');
push('theme swatch + exchange icon',html.includes("v.ic?ce('span'")&&html.includes("width:'9px'"),'branded controls');
push('server v59.12',server.includes("ENGINE_VERSION='v59.12 GLOBAL ARBITRAGE ENGINE · EXCHANGE THEMES SIGNATURE'"),'server');
push('launcher v59.12',launcher.includes('Crypto Screener v59.12 - STARTER'),'launcher');
push('start.bat v59.12',starter.includes('Crypto Screener v59.12 - STARTER'),'starter');
for(const f of ['server.mjs','launcher.mjs','qa_themes_v59_9.mjs']){
 try{execFileSync(process.execPath,['--check',new URL(`./${f}`,import.meta.url).pathname],{stdio:'ignore'});push(`syntax ${f}`,true,'');}
 catch(e){push(`syntax ${f}`,false,e.message);}
}
console.log(JSON.stringify({ok:checks.every(c=>c.ok),passed:checks.filter(c=>c.ok).length,total:checks.length,checks},null,2));
process.exit(checks.every(c=>c.ok)?0:1);
