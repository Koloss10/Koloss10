import fs from 'node:fs';
import assert from 'node:assert/strict';

const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const server=fs.readFileSync('./server.mjs','utf8');
const checks=[];
const pass=(name,ok,detail='')=>{checks.push({name,ok:Boolean(ok),detail});assert.ok(ok,`${name}: ${detail}`);};

pass('v59.3 label',/v\d+(\.\d+)? GLOBAL ARBITRAGE ENGINE/.test(html)&&/v\d+(\.\d+)? GLOBAL ARBITRAGE ENGINE/.test(server));
pass('settings laboratory accent is defined',html.includes("ce(LaboratoryCenter,{T,accent:T.acc,onOpenModule})"));
const settingsFn=html.split('function SettingsTab({',2)[1]?.split('function LaboratoryCenter(',2)[0]||'';
pass('settings tab no longer references free accent',!settingsFn.includes("ce(LaboratoryCenter,{T,accent,onOpenModule})"));
pass('render error boundary',/class AppErrorBoundary/.test(html)&&/CSP_APP_RENDER/.test(html));
pass('wiki safe term filtering',/const safeTerms=Array\.isArray\(WIKI_TERMS\)/.test(html)&&/safeTerms\.filter/.test(html));
pass('lab runner present',/LaboratoryCenter/.test(html)&&/Test Lab/.test(html));
console.log(JSON.stringify({ok:true,checks},null,2));
