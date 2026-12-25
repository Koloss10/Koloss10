import fs from 'node:fs';
import assert from 'node:assert/strict';

const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const server=fs.readFileSync('./server.mjs','utf8');
const checks=[]; const pass=(name,ok,detail='')=>{checks.push({name,ok:Boolean(ok),detail});assert.ok(ok,`${name}: ${detail}`);};

pass('v59.x label',/v\d+(\.\d+)? GLOBAL ARBITRAGE ENGINE/.test(html)&&/v\d+(\.\d+)? GLOBAL ARBITRAGE ENGINE/.test(server));
pass('terminal theme guarded',/normalizeThemeKey/.test(html)&&/Object\.prototype\.hasOwnProperty\.call\(TH,v\)/.test(html));
pass('render error boundary',/class AppErrorBoundary/.test(html)&&/CSP_APP_RENDER/.test(html));
pass('wiki safe term filtering',/const safeTerms=Array\.isArray\(WIKI_TERMS\)/.test(html)&&/safeTerms\.filter/.test(html));
pass('wiki svg ids unique',/const markerId='wiki-arr-/.test(html)&&/markerEnd:`url\(#\$\{markerId\}\)`/.test(html));
pass('wiki terminal section',/\['terminal','🟩 Термінал'\]/.test(html)&&/section==='terminal'/.test(html));
pass('preset size/risk controls',/notionalFactor:\.65/.test(html)&&/maxTotalNotionalFactor:\.75/.test(html)&&/capitalUtilizationPct:70/.test(html)&&/notionalFactor:1\.25/.test(html)&&/capitalUtilizationPct:95/.test(html));
pass('preset applied to bot config',/notionalFactor:p\.notionalFactor/.test(html)&&/capitalUtilizationPct:p\.capitalUtilizationPct/.test(html)&&/takeProfitNetPct:p\.takeProfitNetPct/.test(html));
pass('preset changes cycle sizing (server engine)',/function botSizeEntry/.test(server)&&/notionalPerLeg\*cfg\.notionalFactor/.test(server)&&/maxChildOrderNotional\*cfg\.maxChildOrderFactor/.test(server)&&/api\/bot\/tick/.test(html));
pass('server normalizes preset controls',/x\.notionalFactor=clampNum/.test(server)&&/x\.capitalUtilizationPct=clampNum/.test(server));
console.log(JSON.stringify({ok:true,checks},null,2));
