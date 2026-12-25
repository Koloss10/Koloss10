// Test-only preload: makes the SERVER's outbound exchange calls (order books) hit synthetic data. Not shipped.
import fs from 'node:fs';
const flag=process.env.CS_MOCK_FLAG; const real=globalThis.fetch;
const SYMS=Array.from({length:30},(_,i)=>({s:'C'+i+'USDT',p:[0.5,3,25,180,2500,60000][i%6]*(1+i*.01)}));
const conv=()=>{try{return fs.readFileSync(flag,'utf8').trim()==='conv';}catch{return false;}};
const pBy=(i)=>SYMS[i].p*(1+(conv()?0:((i%6)-2)*0.0016));
const book=(mid,n=40)=>{const bids=[],asks=[];for(let k=0;k<n;k++){const q=(30000/mid).toFixed(6);bids.push([(mid*(1-0.00005-k*0.0001)).toFixed(8),q]);asks.push([(mid*(1+0.00005+k*0.0001)).toFixed(8),q]);}return {bids,asks};};
const J=o=>new Response(JSON.stringify(o),{status:200,headers:{'Content-Type':'application/json'}});
globalThis.fetch=(url,o)=>{url=String(url);const m=url.match(/[?&]symbol=([A-Z0-9]+)/);const i=m?SYMS.findIndex(x=>x.s===m[1]):-1;
  if(i>=0&&/binance\.com.*\/depth/.test(url)){const b=book(SYMS[i].p);return Promise.resolve(J({lastUpdateId:1,E:Date.now(),T:Date.now(),bids:b.bids,asks:b.asks}));}
  if(i>=0&&/bybit\.com\/v5\/market\/orderbook/.test(url)){const b=book(pBy(i));return Promise.resolve(J({retCode:0,result:{s:m[1],b:b.bids,a:b.asks,ts:Date.now(),u:1}}));}
  return real(url,o);};
