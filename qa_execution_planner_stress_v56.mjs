import {planExecution,simulatePartialFill} from './execution_planner.mjs';
function assert(c,m){if(!c)throw new Error(m)}
let seed=0x9E3779B9>>>0; function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
const steps=[1,.5,.25,.1,.05,.01,.005,.001,.0001,.00001];
let bad=0,abort=0,reduced=0,ready=0,sliced=0,hedge=0; const examples=[];
const start=Date.now();
for(let i=0;i<1000000;i++){
  const pa=0.05+rand()*5000, spread=.0005+rand()*.03;
  const target=5+rand()*50000;
  const stepA=steps[(rand()*steps.length)|0],stepB=steps[(rand()*steps.length)|0];
  const depthA=rand()*500+0.01, depthB=rand()*500+0.01;
  const bookA={asks:[[pa,depthA],[pa*(1+.0005),rand()*500+.01],[pa*(1+.0015),rand()*1000+.01]],bids:[[pa*(1-.0005),rand()*500+.01],[pa*(1-.001),rand()*1000+.01]]};
  const pb=pa*(1+spread), bookB={asks:[[pb*(1+.001),rand()*500+.01],[pb*(1+.002),rand()*500+.01]],bids:[[pb,depthB],[pb*(1-.0007),rand()*500+.01],[pb*(1-.0015),rand()*1000+.01]]};
  const maxOrders=1+((rand()*12)|0),maxOrderA=.1+rand()*100,maxOrderB=.1+rand()*100;
  const maxSlip=.02+rand()*1.5, drift=rand()*50;
  const p=planExecution({targetNotional:target,maxSlippagePct:maxSlip,driftBpsPerSlice:drift,buySide:rand()<.5?'A':'B',books:{a:bookA,b:bookB},ruleA:{venue:'A',qtyStep:stepA,minQty:stepA,minNotional:5,maxOrderQty:maxOrderA,maxOrders:maxOrders,maxMarketNotional:Math.random()<.2?5000:Infinity},ruleB:{venue:'B',qtyStep:stepB,minQty:stepB,minNotional:5,maxOrderQty:maxOrderB,maxOrders:1+((rand()*12)|0),maxMarketNotional:Math.random()<.2?5000:Infinity}});
  if(p.status==='ABORT')abort++; else if(p.status==='REDUCED')reduced++; else ready++;
  if((p.action||'').includes('SLICED'))sliced++;
  const sum=p.slices.reduce((s,x)=>s+x.qty,0);
  const maxPer=p.limits.perOrderQty;
  const maxOrd=p.limits.maxOrders;
  const step=p.commonStep;
  const stepOk=Math.abs((p.executableQty/step)-Math.round(p.executableQty/step))<1e-6 || p.executableQty===0;
  const orderOk=p.slices.length<=maxOrd && p.slices.every(x=>x.qty<=maxPer+1e-8 && (Math.abs((x.qty/step)-Math.round(x.qty/step))<1e-6 || !Number.isFinite(step)));
  const sumOk=Math.abs(sum-p.executableQty)<1e-7*Math.max(1,p.executableQty);
  const slipOk=!p.ok || (p.actual.buySlipPct<=maxSlip+1e-8 && p.actual.sellSlipPct<=maxSlip+1e-8);
  const minNotionalOk=!p.ok || p.actual.minNotionalOk;
  const targetOk=p.executableQty<=p.targetQty+1e-8;
  if(!(stepOk&&orderOk&&sumOk&&slipOk&&minNotionalOk&&targetOk)){
    bad++; if(examples.length<5)examples.push({i,p,stepOk,orderOk,sumOk,slipOk,minNotionalOk,targetOk});
  }
  if(p.ok && p.executableQty>0){const a=simulatePartialFill(p,100,rand()*100); if(a.matchedQty>a.fillAQty+1e-8||a.matchedQty>a.fillBQty+1e-8||a.residualA< -1e-9||a.residualB< -1e-9){bad++; if(examples.length<5)examples.push({i,partial:a});} if(a.hedgeRequired)hedge++;}
}
console.log(JSON.stringify({loops:1000000,bad,abort,reduced,ready,sliced,hedge,elapsedMs:Date.now()-start,examples},null,2));
assert(bad===0,'stress invariant failures: '+bad);
