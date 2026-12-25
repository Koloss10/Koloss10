import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
function fn(name){const m=html.match(new RegExp(`function\\s+${name}\\s*\\([^)]*\\)\\s*\\{`));if(!m)throw new Error('missing '+name);let start=m.index,end=start+m[0].length,depth=1;for(let i=end;i<html.length;i++){if(html[i]==='{')depth++;else if(html[i]==='}')if(--depth===0)return html.slice(start,i+1);}throw new Error('unclosed '+name);}
const src=`const BNF={mk:0.02,tk:0.05,maker:0.02,taker:0.05},BBF={mk:0.01,tk:0.06,maker:0.01,taker:0.06},CROSS_FEES={binance:.05,bybit:.06,okx:.05,bitget:.06,gate:.05};\nconst venueIdFromRef=v=>String(v||'').toLowerCase().includes('binance')?'binance':String(v||'').toLowerCase().includes('bybit')?'bybit':String(v||'').toLowerCase().includes('okx')?'okx':String(v||'').toLowerCase().includes('bitget')?'bitget':String(v||'').toLowerCase().includes('gate')?'gate':String(v||'');\nconst crossFeePct=(settings,venue)=>+(settings?.crossFees?.[venue]?.[settings?.crossFeeType||'taker'] ?? CROSS_FEES[venue] ?? 0);\n${fn('calcPairFees')}\n${fn('calcModeFromType')}\n${fn('calcEdgePct')}\n${fn('calcPnlModel')}\n`; 
const sandbox={};vm.createContext(sandbox);vm.runInContext(src+'globalThis.calcPnlModel=calcPnlModel;',sandbox);
const calc=sandbox.calcPnlModel;
const kinds=['funding','spot','futures','futuresSpot','basis'];
const venues=['binance','bybit','okx','bitget','gate'];
let bad=0;const examples=[];
for(let i=0;i<100000;i++){
  const kind=kinds[i%kinds.length],a=venues[(i*7)%venues.length],b=venues[(i*11+3)%venues.length];
  const edge=-1+((i*37)%1000)/100,notional=10+((i*53)%200000),capital=50+((i*71)%200000),lev=1+((i*97)%20);
  const r={edge,fundingEdge:edge,basis:edge,fsEdge:edge,execGross:edge,a:{venueId:a},b:{venueId:b}};
  const settings={crossFeeType:'taker',crossFees:Object.fromEntries(venues.map(v=>[v,{taker:v===a?.06:.05,maker:.02}]))};
  const x=calc({r,kind,notional,capital,lev,feeT:'taker',hours:8,settings});
  const tol=1e-8;
  const feeExpected=x.effectiveNotional*x.roundTripFeePct/100;
  if(Math.abs(x.feesUsd-feeExpected)>tol||x.effectiveNotional>x.notional+tol||x.effectiveNotional< -tol||!Number.isFinite(x.net)||x.net-(x.gross-x.feesUsd)>1e-7||x.net-(x.gross-x.feesUsd)<-1e-7||x.margin< -tol||x.capitalUtil< -tol){bad++;if(examples.length<5)examples.push({i,kind,x});}
}
const deterministic=[];
for(const [kind,cap,lev,n] of [['spot',1000,1,10000],['futures',1000,10,10000],['futuresSpot',1000,5,10000],['funding',1000,1,10000],['basis',1000,5,10000]]){
  const x=calc({r:{edge:.5,fundingEdge:.5,basis:.5,fsEdge:.5,execGross:.5,a:{venueId:'binance'},b:{venueId:'bybit'}},kind,notional:n,capital:cap,lev,feeT:'taker',hours:8,settings:{crossFeeType:'taker',crossFees:{binance:{taker:.05},bybit:{taker:.06}}}});deterministic.push({kind,effective:x.effectiveNotional,fees:x.feesUsd,net:x.net,margin:x.margin,roi:x.roi});
}
console.log(JSON.stringify({ok:bad===0,randomCases:100000,bad,deterministic,examples},null,2));
process.exitCode=bad===0?0:1;
