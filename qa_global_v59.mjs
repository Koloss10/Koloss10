import assert from 'node:assert/strict';
import fs from 'node:fs';
import { adapterCatalog, adapterRule } from './exchange_adapters.mjs';
import { simulateOrderLifecycle, reconcileTwoLegs } from './order_lifecycle.mjs';
import { planExecution, plannerScenarioMatrix } from './execution_planner.mjs';

const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const checks=[];const pass=(name,ok,detail='')=>{checks.push({name,ok:Boolean(ok),detail});assert.ok(ok,`${name}: ${detail}`)};
pass('main html present',html.length>350000,`bytes=${html.length}`);
pass('profile',/function\s+ProfileView/.test(html));
pass('signals',/function\s+CrossSignalsTab/.test(html)&&/Арбітражний графік/.test(html));
pass('watchlist',/function\s+WatchlistTab/.test(html));
pass('calculator',/InlinePnL|ExecSimulator|calcPnlModel/.test(html));
pass('system health',/function\s+SystemHealth/.test(html));
pass('bot settings',/Treasury режим/.test(html)&&/FOK_LIMIT/.test(html)&&/Take Profit/.test(html)&&/Stop Loss/.test(html));
pass('funding/basis disabled for bot',/allowFunding:false/.test(fs.readFileSync('./server.mjs','utf8'))&&/allowBasis:false/.test(fs.readFileSync('./server.mjs','utf8')));
const cat=adapterCatalog();pass('5 adapters',cat.venues.length===5);pass('live blocked',cat.liveTrading===false);
for(const v of cat.venues){for(const m of ['spot','futures','futuresSpot']){const r=adapterRule(v.id,m,'BTCUSDT');pass(`adapter ${v.id}/${m}`,r.source==='fixture'&&r.symbol==='BTCUSDT');}}
let fail=0,recfail=0;
for(let i=0;i<10000;i++){
  const pct=(i*37)%101; const r=simulateOrderLifecycle({orderId:'qa'+i,symbol:'BTCUSDT',side:i%2?'SELL':'BUY',type:['MARKET','LIMIT','IOC_LIMIT','FOK_LIMIT'][i%4],requestedQty:5,limitPrice:100.2,book:[[100,5],[100.1,5]],fillPct:pct,feePct:.05,step:.001,slippageBudgetPct:.5,maxRequotes:2,requotes:i%3});
  if(r.filledQty<0||r.filledQty>r.requestedQty+1e-9)fail++;
  const rr=reconcileTwoLegs({filledQty:r.filledQty},{filledQty:r.filledQty*((i%7)===0?.6:1)},.001);
  if(rr.matchedQty>Math.min(r.filledQty,r.filledQty)+1e-9||rr.residualA<0||rr.residualB<0)recfail++;
}
pass('10k lifecycle stress',fail===0,`fail=${fail}`);pass('10k reconciliation stress',recfail===0,`fail=${recfail}`);
const plans=plannerScenarioMatrix().map(planExecution);pass('planner matrix',plans.length===6&&plans.every(x=>['READY','REDUCED','ABORT'].includes(x.status)));
console.log(JSON.stringify({ok:true,version:'v59 GLOBAL ARBITRAGE ENGINE · UX/LAB UPGRADE',checks},null,2));
