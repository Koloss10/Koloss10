import fs from "fs";
const f=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const required=['binance','kucoin','htx','bitget','okx','dark','gray','term','navy','amber','light','contrast','ocean','csp-theme-system','csp-nav-active','Швидкий вибір теми'];
let pass=0; for(const x of required){ if(f.includes(x)){pass++; console.log('PASS',x);} else console.log('FAIL',x); }
const old= f.match(/const TH=\{/); if(old){console.log('PASS theme registry')} else console.log('FAIL theme registry');
console.log(`${pass}/${required.length} theme presence checks`);
if(pass!==required.length)process.exit(1);
