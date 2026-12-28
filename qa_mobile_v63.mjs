// Мобільна верстка Okavo Bridge: правила лише для вузького екрана, гачки класів на місці.
import fs from 'node:fs';
const h = fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8');
let n = 0; const fails = []; const ok = (c, m) => { n++; if (!c) fails.push(m); };
const m = h.match(/@media \(max-width:760px\)\{([\s\S]*?)\n  \}\n/); ok(m, 'phone media block exists');
const css = m ? m[1] : '';
ok(/\.csp-side-rail\{top:auto;[^}]*flex-direction:row/.test(css), 'side rail becomes bottom bar');
ok(/\.csp-tabs\{flex-wrap:nowrap!important;overflow-x:auto/.test(css), 'tabs scroll in one row');
ok(/input,\.csp-app select,\.csp-app textarea\{font-size:16px!important/.test(css), 'inputs 16px so iOS does not zoom');
ok(/\.csp-float-win\{/.test(css) && /\.csp-ctx-win\{/.test(css), 'coin windows fit the phone');
for (const c of ["className:'csp-tabs'", "className:'csp-float-win'", "className:'csp-ctx-win'"]) ok(h.split(c).length === 2, `hook ${c}`);
ok(h.split("className:'csp-hide-m'").length - 1 >= 3, 'secondary text hidden on phone');
ok(h.includes("useEffect(()=>{const el=document.querySelector('.csp-tabs .csp-nav-active')"), 'active tab scrolled into view');
if (fails.length) { console.log(fails.map((f) => 'FAIL ' + f).join('\n')); process.exit(1); }
console.log(`mobile layout: ${n} checks PASS`);
