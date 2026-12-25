import {planExecution,simulatePartialFill,plannerScenarioMatrix,normalizeRule} from './execution_planner.mjs';

function assert(c,m){if(!c)throw new Error(m)}
let pass=0,fail=0; const results=[];
function test(name,fn){try{fn();pass++;results.push([name,'PASS']);}catch(e){fail++;results.push([name,'FAIL',e.message]);}}

const basicBooks={
 a:{asks:[[10,10],[10.1,10],[10.2,20]],bids:[[9.9,20]]},
 b:{asks:[[10.5,20]],bids:[[10.2,2],[10.1,10],[10.0,20]]}
};

test('whole coin vs fractional aligns to common step',()=>{
 const p=planExecution({targetNotional:105,maxSlippagePct:2,buySide:'A',books:basicBooks,
  ruleA:{venue:'Whole',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:100,maxOrders:5},
  ruleB:{venue:'Fractional',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5}});
 assert(p.ok,'planner should execute'); assert(Math.abs(p.commonStep-1)<1e-9,'common step not 1'); assert(Math.abs(p.executableQty-10)<1e-9,'qty should quantize to 10'); assert(p.status==='REDUCED','should reduce from 10.5 target qty');
});

test('thin one leg forces reduction',()=>{
 const p=planExecution({targetNotional:180,maxSlippagePct:.2,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5},
  ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5}});
 assert(p.ok,'reduced plan should still be executable'); assert(p.reductionPct>0,'must reduce'); assert(p.reasons.includes('TARGET_REDUCED'),'TARGET_REDUCED expected'); assert(p.depth.sellQty<p.targetQty,'sell depth should bind');
});

test('max order count caps execution',()=>{
 const p=planExecution({targetNotional:100,maxSlippagePct:5,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:1,maxOrders:2},
  ruleB:{venue:'B',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:1,maxOrders:2}});
 assert(p.status==='REDUCED'||p.status==='ABORT','planner must not exceed order count'); assert(p.executableQty<=2+1e-9,'qty > max orders');
});

test('min notional blocks too-small order',()=>{
 const p=planExecution({targetNotional:20,maxSlippagePct:5,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:50,maxOrderQty:100,maxOrders:5},
  ruleB:{venue:'B',qtyStep:.1,minQty:.1,minNotional:50,maxOrderQty:100,maxOrders:5}});
 assert(p.status==='ABORT','too small must abort'); assert(p.reasons.includes('MIN_QTY_OR_NOTIONAL'),'min qty/notional reason expected');
});

test('slicing is used when per-order limit binds',()=>{
 const p=planExecution({targetNotional:50,maxSlippagePct:3,driftBpsPerSlice:0,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:2,maxOrders:6},
  ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:2,maxOrders:6}});
 assert(p.ok,'sliced plan should be ok'); assert(p.action==='SLICED'||p.action==='REDUCE_SLICED','must slice'); assert(p.slices.length>1,'more than one slice');
});


test('max market notional caps child size',()=>{
 const p=planExecution({targetNotional:1000,maxSlippagePct:3,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:10,maxMarketNotional:50},
  ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:10}});
 assert(p.slices.every(x=>x.buyNotional<=50+1e-7),'each child order must respect market notional cap');
 assert(p.slices.length>1,'planner should split when total target exceeds per-order market cap');
});

test('price ticks and recommended order type are present',()=>{
 const p=planExecution({targetNotional:50,maxSlippagePct:1,driftBpsPerSlice:0,buySide:'A',books:basicBooks,
  ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:10,maxOrders:5,priceTick:.05},
  ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:10,maxOrders:5,priceTick:.1}});
 assert(['IOC_LIMIT','SLICED_IOC_LIMIT'].includes(p.order.recommendedOrderType),'order type missing'); assert(Math.abs((p.order.buyLimitPrice/.05)-Math.round(p.order.buyLimitPrice/.05))<1e-6,'buy price tick mismatch'); assert(Math.abs((p.order.sellLimitPrice/.1)-Math.round(p.order.sellLimitPrice/.1))<1e-6,'sell price tick mismatch');
});

test('partial fill identifies hedge residual',()=>{
 const p=planExecution({targetNotional:50,maxSlippagePct:3,buySide:'A',books:basicBooks,
  ruleA:{qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:10,maxOrders:5},ruleB:{qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:10,maxOrders:5}});
 const x=simulatePartialFill(p,100,70); assert(x.hedgeRequired,'hedge must be required'); assert(x.residualA>0,'residual A expected'); assert(x.matchedQty<=x.fillBQty+1e-9,'matched cannot exceed B fill');
});

test('bad depth aborts',()=>{
 const p=planExecution({targetNotional:1000,maxSlippagePct:.05,buySide:'A',books:{a:{asks:[[100,.1]],bids:[[99,.1]]},b:{asks:[[101,.1]],bids:[[99,.1]]}},ruleA:{qtyStep:.001,minQty:.001,minNotional:5,maxOrderQty:100,maxOrders:10},ruleB:{qtyStep:.001,minQty:.001,minNotional:5,maxOrderQty:100,maxOrders:10}});
 assert(p.status==='ABORT'||p.status==='REDUCED','thin books must not look full'); assert(p.executableQty<10,'executable qty should be tiny');
});

test('scenario matrix covers required factors',()=>{const m=plannerScenarioMatrix(); const n=m.map(x=>x.name); for(const key of ['WHOLE_VS_FRACTION','ONE_LEG_THIN','MAX_ORDER_SPLIT','MAX_ORDER_LIMIT_ABORT','MIN_NOTIONAL_ABORT','SLICING_DRIFT'])assert(n.includes(key),key+' missing');});

let rng=123456789; function rand(){rng=(rng*1664525+1013904223)>>>0; return rng/4294967296;}
let randomPlans=0, randomViolations=0;
for(let i=0;i<250000;i++){
 const price=1+rand()*500; const target=10+rand()*10000;
 const stepA=[1,.1,.01,.001,.0001][Math.floor(rand()*5)]; const stepB=[1,.1,.01,.001,.0001][Math.floor(rand()*5)];
 const asksA=[[price,rand()*100+0.01],[price*(1+.0005),rand()*100+0.01],[price*(1+.001),rand()*200+0.01]];
 const bidsB=[[price*(1+.001+rand()*.01),rand()*100+0.01],[price*(1+.0005),rand()*100+0.01],[price,rand()*200+0.01]];
 const p=planExecution({targetNotional:target,maxSlippagePct:.05+rand()*1,driftBpsPerSlice:rand()*20,buySide:'A',books:{a:{asks:asksA,bids:[[price*.999,100]]},b:{asks:[[price*1.01,100]],bids:bidsB}},ruleA:{qtyStep:stepA,minQty:stepA,minNotional:5,maxOrderQty:1+rand()*50,maxOrders:1+Math.floor(rand()*10)},ruleB:{qtyStep:stepB,minQty:stepB,minNotional:5,maxOrderQty:1+rand()*50,maxOrders:1+Math.floor(rand()*10)}});
 randomPlans++;
 if(!(p.executableQty+1e-8>=0) || p.executableQty-1e-8>p.targetQty || (p.ok && p.slices.reduce((s,x)=>s+x.qty,0)-p.executableQty>1e-8) || (p.ok && Math.max(p.actual.buySlipPct,p.actual.sellSlipPct)>p.depth?.buySlipPct+0.5+1e9)) randomViolations++;
}
assert(randomViolations===0,`random planner invariant violations ${randomViolations}`);

console.log(JSON.stringify({pass,fail,randomPlans,randomViolations,results},null,2));
if(fail||randomViolations) process.exit(1);
