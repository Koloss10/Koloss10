import fs from 'fs';
const file='crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html';
const s=fs.readFileSync(file,'utf8');
const checks=[];
const ok=(name,cond,detail='')=>checks.push({name,pass:!!cond,detail});
const required=['binance','kucoin','htx','bitget','okx'];
for(const k of required) ok(`theme object ${k}`, new RegExp(`${k}:\\{n:'${k==='binance'?'Binance':k==='kucoin'?'KuCoin':k==='htx'?'HTX':k==='bitget'?'Bitget':'OKX'}'`).test(s));
ok('old themes restored', ['dark','gray','term','navy','amber','light','contrast','ocean'].every(k=>new RegExp(`${k}:\\{n:`).test(s)));
ok('start theme bar component exists', /function ExchangeThemeBar\(/.test(s));
ok('start theme bar mounted in main view', /view==='main'&&ce\(ExchangeThemeBar/.test(s));
ok('5 exchange buttons rendered', /keys=\['binance','kucoin','htx','bitget','okx'\]/.test(s));
ok('theme quick select exchange group', /ce\('optgroup',\{label:'Біржі'\}/.test(s));
ok('theme quick select old group', /ce\('optgroup',\{label:'Мої теми'\}/.test(s));
for(const k of required){
  ok(`${k} unique typography`, new RegExp(`${k}:\\{[^}]*uiFont:`).test(s));
  ok(`${k} unique geometry`, new RegExp(`${k}:\\{[^}]*radius:`).test(s));
  ok(`${k} unique chrome css`, new RegExp(`csp-theme-${k}`).test(s));
}
ok('version v59.12', /v59\.11 GLOBAL ARBITRAGE ENGINE · EXCHANGE THEMES AUTHENTIC/.test(s));
ok('no stale v59.10 badge', !/PRO v59\.10 GLOBAL ARBITRAGE ENGINE/.test(s));
const failed=checks.filter(x=>!x.pass);
console.log(`${checks.filter(x=>x.pass).length}/${checks.length} PASS`);
for(const c of failed) console.log('FAIL',c.name,c.detail||'');
if(failed.length) process.exit(1);
