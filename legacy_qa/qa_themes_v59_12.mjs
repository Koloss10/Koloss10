import fs from 'fs';
const file='crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html';
const s=fs.readFileSync(file,'utf8');
const checks=[];
const ok=(name,cond,detail='')=>checks.push({name,pass:!!cond,detail});
const exchange=['binance','kucoin','htx','bitget','okx'];
const old=['dark','gray','term','navy','amber','light','contrast','ocean'];
for(const k of exchange){
  ok(`${k} renamed skin`, /n:'[^']+',source:/.test(s.slice(s.indexOf(`${k}:{`),s.indexOf(`${k}:{`)+500)));
  ok(`${k} unique ui font`, new RegExp(`${k}:\{[^}]*uiFont:`).test(s));
  ok(`${k} unique min font`, new RegExp(`${k}:\{[^}]*minFs:`).test(s));
  ok(`${k} unique buttons`, new RegExp(`csp-theme-${k} \.csp-app button`).test(s));
  ok(`${k} unique icon style`, new RegExp(`csp-theme-${k} \.csp-theme-icon`).test(s));
}
ok('old themes restored', old.every(k=>new RegExp(`${k}:\{n:`).test(s)));
ok('signature theme bar mounted', /Signature skins/.test(s)&&/view==='main'&&ce\(ExchangeThemeBar/.test(s));
ok('nav uses themed icons', /csp-nav-icon/.test(s)&&/T\.icons/.test(s));
ok('effective minimum font is applied', /effectiveFs=Math\.max/.test(s)&&/fs:effectiveFs/.test(s));
ok('server version v59.12', /v59\.12 GLOBAL ARBITRAGE ENGINE/.test(fs.readFileSync('server.mjs','utf8')));
ok('launcher exact version + cache bust', /REQUIRED_VERSION = 'v59\.12'/.test(fs.readFileSync('launcher.mjs','utf8')) && /build=/.test(fs.readFileSync('launcher.mjs','utf8')));
const failed=checks.filter(x=>!x.pass); console.log(`${checks.filter(x=>x.pass).length}/${checks.length} PASS`); failed.forEach(c=>console.log('FAIL',c.name,c.detail||'')); if(failed.length)process.exit(1);
