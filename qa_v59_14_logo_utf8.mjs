import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root=path.dirname(fileURLToPath(import.meta.url));
const html=fs.readFileSync(path.join(root,'crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html'),'utf8');
const checks=[
 ['DOCTYPE + html/lang',html.startsWith('<!doctype html>')&&html.includes('<html lang="uk">')],
 ['UTF-8 meta',html.includes('<meta charset="UTF-8">')&&html.includes('text/html; charset=UTF-8')],
 ['Variant 7 side rail',html.includes('csp-side-rail')&&html.includes('Профіль / Налаштування')],
 ['Variant 10 splash',html.includes('csp-splash-card')&&html.includes('Сканування ринків')],
 ['ChartLink logo',html.includes("strokeDasharray:'88 28'")&&html.includes('Crypto Screener logo')],
 ['v60.2 build',html.includes('v60.2 GLOBAL ARBITRAGE ENGINE · BOT DIAGNOSTICS')],
];
let ok=0;for(const [n,p] of checks){console.log(`${p?'PASS':'FAIL'} · ${n}`);if(p)ok++;}
console.log(`${ok}/${checks.length} PASS`);process.exit(ok===checks.length?0:1);
