function finite(v, d=0){ const n=Number(v); return Number.isFinite(n)?n:d; }
function clamp(v,a,b){ return Math.max(a, Math.min(b, finite(v,a))); }

function decimalParts(v){
  let s=String(Number(v));
  if(!Number.isFinite(Number(v)) || Number(v)<=0) return {n:0n,d:1n};
  if(/e/i.test(s)) s=Number(v).toFixed(12).replace(/0+$/,'').replace(/\.$/,'');
  const [a,b='']=s.split('.');
  const sign=a.startsWith('-')?-1n:1n;
  const aa=a.replace('-','')||'0';
  const d=10n**BigInt(b.length);
  return {n:sign*(BigInt(aa)*d+BigInt(b||'0')),d};
}
function gcd(a,b){ a=a<0n?-a:a; b=b<0n?-b:b; while(b){ const t=a%b;a=b;b=t;} return a; }
function lcm(a,b){ if(!a||!b)return 0n; return (a/gcd(a,b))*b; }
function decimalLcm(a,b){
  const A=decimalParts(a),B=decimalParts(b);
  const scale=lcm(A.d,B.d);
  const an=A.n*(scale/A.d),bn=B.n*(scale/B.d);
  const lc=lcm(an,bn);
  if(!lc) return Math.max(Number(a)||0,Number(b)||0);
  const out=Number(lc)/Number(scale);
  return Number.isFinite(out)&&out>0?out:Math.max(Number(a)||0,Number(b)||0);
}
function quantizeDown(v,step){
  v=Math.max(0,finite(v)); step=finite(step,1);
  if(!(step>0)) return v;
  const units=Math.floor((v/step)+1e-10);
  return units*step;
}
function quantizeUp(v,step){
  v=Math.max(0,finite(v)); step=finite(step,1);
  if(!(step>0)) return v;
  const units=Math.ceil((v/step)-1e-10);
  return units*step;
}

function quantizePrice(v,tick,side){
  v=Math.max(0,finite(v)); tick=finite(tick,0);
  if(!(tick>0)) return v;
  const units=side==='buy'?Math.floor((v/tick)+1e-10):Math.ceil((v/tick)-1e-10);
  return units*tick;
}

export function normalizeRule(input={}){
  return {
    venue:String(input.venue||''),
    symbol:String(input.symbol||''),
    qtyStep:finite(input.qtyStep,1),
    minQty:finite(input.minQty,0),
    minNotional:finite(input.minNotional,0),
    maxOrderQty: input.maxOrderQty==null?Infinity:Math.max(0,finite(input.maxOrderQty,Infinity)),
    maxOrders: input.maxOrders==null?Infinity:Math.max(1,Math.floor(finite(input.maxOrders,Infinity))),
    priceTick:finite(input.priceTick,0),
    maxMarketNotional: input.maxMarketNotional==null?Infinity:Math.max(0,finite(input.maxMarketNotional,Infinity)),
    wholeCoin:Boolean(input.wholeCoin||false),
    contractMultiplier:finite(input.contractMultiplier,1)
  };
}

function maxQtyWithinSlip(levels, maxSlipPct, side){
  const xs=Array.isArray(levels)?levels.filter(x=>Array.isArray(x)&&Number(x[0])>0&&Number(x[1])>0):[];
  if(!xs.length) return {qty:0,notional:0,avg:null,slipPct:null,best:null};
  const best=Number(xs[0][0]);
  const allowed=Math.max(0,finite(maxSlipPct,0));
  const target=side==='buy' ? best*(1+allowed/100) : best*(1-allowed/100);
  let qty=0,cost=0;
  for(const [pp,qq] of xs){
    const p=Number(pp),q=Number(qq); if(!(p>0&&q>0))continue;
    const nq=qty+q,nc=cost+p*q,avg=nc/nq;
    const slip=side==='buy'?((avg/best-1)*100):((1-avg/best)*100);
    if(slip<=allowed+1e-12){ qty=nq;cost=nc;continue; }
    const denom=p-target;
    let take=0;
    if(Math.abs(denom)>1e-12){ take=(target*qty-cost)/denom; }
    take=Math.max(0,Math.min(q,take));
    if(take>1e-12){ qty+=take;cost+=p*take; }
    break;
  }
  const avg=qty>0?cost/qty:null;
  const slip=avg&&best ? (side==='buy'?(avg/best-1)*100:(1-avg/best)*100):null;
  return {qty,notional:cost,avg,slipPct:slip,best};
}

function vwap(levels,qty,side){
  let remain=Math.max(0,finite(qty)),filled=0,cost=0;
  for(const [pp,qq] of (Array.isArray(levels)?levels:[])){
    const p=Number(pp),q=Number(qq); if(!(p>0&&q>0))continue;
    const take=Math.min(q,remain); if(!(take>0)) break;
    filled+=take;cost+=take*p;remain-=take; if(remain<=1e-12)break;
  }
  const avg=filled>0?cost/filled:null; const best=Array.isArray(levels)&&levels.length?Number(levels[0][0]):null;
  const slip=avg&&best ? (side==='buy'?(avg/best-1)*100:(1-avg/best)*100):null;
  return {qty:filled,notional:cost,avg,slipPct:slip};
}

function splitQty(qty, perOrder, step, maxOrders){
  const s=finite(step,1); const totalUnits=Math.floor((Math.max(0,finite(qty))+s*1e-9)/s);
  const per=finite(perOrder,Infinity);
  const perUnits=Number.isFinite(per)?Math.floor((per+s*1e-9)/s):Infinity;
  if(!(s>0)||totalUnits<=0||perUnits===0) return {slices:[],remaining:totalUnits*s};
  const cap=Number.isFinite(maxOrders)?Math.max(1,Math.floor(maxOrders)):100000;
  const slices=[]; let rem=totalUnits;
  for(let i=0;i<cap&&rem>0;i++){
    const units=Math.min(rem,perUnits===Infinity?rem:perUnits); if(!(units>0))break;
    slices.push(units*s); rem-=units;
  }
  return {slices,remaining:rem*s};
}
function commonMinQty(ruleA,ruleB,commonStep,priceA,priceB,sideA,sideB,maxSlipPct){
  const minQty=Math.max(ruleA.minQty,ruleB.minQty);
  const lowPrice=(p,side)=>side==='sell'?p*(1-Math.max(0,maxSlipPct)/100):p;
  const pa=Math.max(lowPrice(priceA,sideA),1e-18), pb=Math.max(lowPrice(priceB,sideB),1e-18);
  const qByNotional=Math.max(ruleA.minNotional>0?ruleA.minNotional/pa:0,ruleB.minNotional>0?ruleB.minNotional/pb:0);
  return quantizeUp(Math.max(minQty,qByNotional),commonStep);
}

function planFeasibleQty({maxQty,commonStep,minQty,perOrderMax,maxOrders,books,sideA,sideB,maxSlipPct,driftBpsPerSlice}){
  const upper=quantizeDown(maxQty,commonStep);
  const lower=quantizeUp(minQty,commonStep);
  if(!(upper>=lower&&upper>0))return 0;
  const unitsHi=Math.floor(upper/commonStep+1e-9);
  const unitsLo=Math.ceil(lower/commonStep-1e-9);
  const feasible=(units)=>{
    const qty=units*commonStep;
    const split=splitQty(qty,perOrderMax,commonStep,maxOrders);
    if(split.remaining>commonStep/2||!split.slices.length)return false;
    const va=vwap(books.a,qty,sideA), vb=vwap(books.b,qty,sideB);
    if(va.qty+1e-9<qty||vb.qty+1e-9<qty)return false;
    const driftPct=Math.max(0,(split.slices.length-1)/2)*Math.max(0,driftBpsPerSlice)/100;
    return finite(va.slipPct,Infinity)+driftPct<=maxSlipPct+1e-9 && finite(vb.slipPct,Infinity)+driftPct<=maxSlipPct+1e-9;
  };
  let lo=unitsLo,hi=unitsHi,best=0;
  while(lo<=hi){const mid=Math.floor((lo+hi)/2);if(feasible(mid)){best=mid;lo=mid+1;}else hi=mid-1;}
  return best*commonStep;
}

export function planExecution(input={}){
  const targetNotional=Math.max(0,finite(input.targetNotional,0));
  const maxSlipPct=Math.max(0,finite(input.maxSlippagePct,0.2));
  const driftBps=Math.max(0,finite(input.driftBpsPerSlice,0));
  const A=normalizeRule(input.ruleA||{}),B=normalizeRule(input.ruleB||{});
  const buySide=String(input.buySide||'A').toUpperCase()==='B'?'B':'A';
  const books={a:{asks:input.books?.a?.asks||[],bids:input.books?.a?.bids||[]},b:{asks:input.books?.b?.asks||[],bids:input.books?.b?.bids||[]}};
  const buyBook=buySide==='A'?books.a.asks:books.b.asks;
  const sellBook=buySide==='A'?books.b.bids:books.a.bids;
  const buyRule=buySide==='A'?A:B, sellRule=buySide==='A'?B:A;
  const bestBuy=Number(buyBook?.[0]?.[0]||0),bestSell=Number(sellBook?.[0]?.[0]||0);
  const commonStep=decimalLcm(A.qtyStep,B.qtyStep);
  const sideA=buySide==='A'?'buy':'sell', sideB=buySide==='A'?'sell':'buy';
  const minQty=buySide==='A'?commonMinQty(A,B,commonStep,bestBuy,bestSell,sideA,sideB,maxSlipPct):commonMinQty(B,A,commonStep,bestBuy,bestSell,sideB,sideA,maxSlipPct);
  const targetQty=bestBuy>0?targetNotional/bestBuy:0;
  const depthBuy=maxQtyWithinSlip(buyBook,maxSlipPct,'buy');
  const depthSell=maxQtyWithinSlip(sellBook,maxSlipPct,'sell');
  const depthQty=Math.min(depthBuy.qty,depthSell.qty);
  const capPrice=(side)=>side==='buy'?bestBuy*(1+maxSlipPct/100):bestSell;
  const aMarketCap=(A.maxMarketNotional<Infinity&&capPrice(sideA)>0)?A.maxMarketNotional/capPrice(sideA):Infinity;
  const bMarketCap=(B.maxMarketNotional<Infinity&&capPrice(sideB)>0)?B.maxMarketNotional/capPrice(sideB):Infinity;
  const perOrderMax=Math.min(A.maxOrderQty,B.maxOrderQty,aMarketCap,bMarketCap);
  const maxByOrders=Number.isFinite(perOrderMax)&&Number.isFinite(Math.min(A.maxOrders,B.maxOrders))?perOrderMax*Math.min(A.maxOrders,B.maxOrders):Infinity;
  const rawMax=Math.min(depthQty,maxByOrders,targetQty);
  const qty=planFeasibleQty({maxQty:rawMax,commonStep,minQty,perOrderMax,maxOrders:Math.min(A.maxOrders,B.maxOrders),books:{a:buySide==='A'?books.a.asks:books.a.bids,b:buySide==='A'?books.b.bids:books.b.asks},sideA,sideB,maxSlipPct,driftBpsPerSlice:driftBps});
  const actualBuy=vwap(buyBook,qty,'buy'),actualSell=vwap(sellBook,qty,'sell');
  const driftPct=qty>0?Math.max(0,(splitQty(qty,perOrderMax,commonStep,Math.min(A.maxOrders,B.maxOrders)).slices.length-1)/2)*driftBps/100:0;
  const buySlip=finite(actualBuy.slipPct,Infinity)+driftPct,sellSlip=finite(actualSell.slipPct,Infinity)+driftPct;
  const split=splitQty(qty,perOrderMax,commonStep,Math.min(A.maxOrders,B.maxOrders));
  const slices=split.slices.map((q,i)=>({index:i+1,qty:q,buyNotional:q*(actualBuy.avg||bestBuy),sellNotional:q*(actualSell.avg||bestSell),estimatedDriftPct:i*driftBps/100}));
  const actualBuyN=qty*(actualBuy.avg||0), actualSellN=qty*(actualSell.avg||0);
  const minNotionalOk=actualBuyN+1e-9>=buyRule.minNotional && actualSellN+1e-9>=sellRule.minNotional;
  const reasons=[];

  if(!(bestBuy>0&&bestSell>0))reasons.push('NO_TOP_OF_BOOK');
  if(depthBuy.qty+1e-9<Math.min(targetQty,qty||targetQty))reasons.push('BUY_LEG_DEPTH');
  if(depthSell.qty+1e-9<Math.min(targetQty,qty||targetQty))reasons.push('SELL_LEG_DEPTH');
  if(targetQty>0&&qty+1e-9<targetQty)reasons.push('TARGET_REDUCED');
  if(qty<minQty||qty<=0||!minNotionalOk)reasons.push('MIN_QTY_OR_NOTIONAL');
  if(split.remaining>commonStep/2)reasons.push('ORDER_COUNT_OR_STEP');
  if(buySlip>maxSlipPct+1e-9)reasons.push('BUY_SLIPPAGE');
  if(sellSlip>maxSlipPct+1e-9)reasons.push('SELL_SLIPPAGE');
  const full=targetQty>0&&qty+1e-9>=targetQty;
  const ok=qty>=minQty&&qty>0&&minNotionalOk&&split.remaining<=commonStep/2&&buySlip<=maxSlipPct+1e-9&&sellSlip<=maxSlipPct+1e-9;
  let status='ABORT',action='ABORT';
  if(ok){ if(full){status='READY'; action=slices.length>1?'SLICED':'SINGLE';} else {status='REDUCED';action=slices.length>1?'REDUCE_SLICED':'REDUCE_SINGLE';} }
  const buyLimitPrice=quantizePrice(bestBuy*(1+maxSlipPct/100),buyRule.priceTick,'buy');
  const sellLimitPrice=quantizePrice(bestSell*(1-maxSlipPct/100),sellRule.priceTick,'sell');
  const recommendedOrderType=!ok?'ABORT':slices.length>1?'SLICED_IOC_LIMIT':'IOC_LIMIT';
  return {
    ok, status, action, targetNotional, targetQty, executableQty:qty, executableNotionalBuy:actualBuyN, executableNotionalSell:actualSellN,
    reductionPct:targetQty>0?Math.max(0,(1-qty/targetQty)*100):100,
    commonStep,minQty,bestBuy,bestSell,
    depth:{buyQty:depthBuy.qty,buyNotional:depthBuy.notional,buySlipPct:depthBuy.slipPct,sellQty:depthSell.qty,sellNotional:depthSell.notional,sellSlipPct:depthSell.slipPct},
    rules:{A,B,buyVenue:buyRule.venue,sellVenue:sellRule.venue},
    actual:{buyVwap:actualBuy.avg,sellVwap:actualSell.avg,buySlipPct:buySlip,sellSlipPct:sellSlip,buyNotional:actualBuyN,sellNotional:actualSellN,minNotionalOk,driftPct,slices:slices.length},
    limits:{perOrderQty:perOrderMax,maxOrders:Math.min(A.maxOrders,B.maxOrders),maxByOrders},
    order:{recommendedOrderType,buyLimitPrice,sellLimitPrice,buyPriceTick:buyRule.priceTick,sellPriceTick:sellRule.priceTick},
    slices,reasons:[...new Set(reasons)],
    hedge:{plannedQty:qty,commonStep,matchedQty:qty,residualA:0,residualB:0},
    note:'Planner is venue-rule + orderbook simulation. It does not place orders and does not guarantee fills.'
  };
}

export function simulatePartialFill(plan, fillA=100, fillB=100){
  const q=Math.max(0,finite(plan?.executableQty,0));
  const a=q*clamp(fillA,0,100)/100,b=q*clamp(fillB,0,100)/100;
  const matched=quantizeDown(Math.min(a,b),Math.max(plan?.commonStep||1e-12,1e-12));
  return {plannedQty:q,fillAQty:a,fillBQty:b,matchedQty:matched,residualA:Math.max(0,a-matched),residualB:Math.max(0,b-matched),hedgeRequired:Math.abs(a-b)>Math.max(plan?.commonStep||1e-12,1e-12),fullyMatched:Math.abs(a-b)<=Math.max(plan?.commonStep||1e-12,1e-12)};
}

export function plannerScenarioMatrix(){
  const bookA={asks:[[10,10],[10.1,10],[10.2,20]],bids:[[9.9,10],[9.8,20]]};
  const bookB={asks:[[10.5,10],[10.6,20]],bids:[[10.2,2],[10.1,10],[10.0,20]]};
  const base={targetNotional:100, maxSlippagePct:1, driftBpsPerSlice:2, buySide:'A',books:{a:bookA,b:bookB}};
  return [
    {name:'WHOLE_VS_FRACTION',...base,ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:100,maxOrders:5},ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5}},
    {name:'ONE_LEG_THIN',...base,ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5},ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5},targetNotional:180,maxSlippagePct:.2},
    {name:'MAX_ORDER_SPLIT',...base,ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:2,maxOrders:6},ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:2,maxOrders:6},targetNotional:50},
    {name:'MAX_ORDER_LIMIT_ABORT',...base,ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:1,maxOrders:2},ruleB:{venue:'B',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:1,maxOrders:2},targetNotional:100},
    {name:'MIN_NOTIONAL_ABORT',...base,ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:50,maxOrderQty:100,maxOrders:5},ruleB:{venue:'B',qtyStep:.1,minQty:.1,minNotional:50,maxOrderQty:100,maxOrders:5},targetNotional:20},
    {name:'SLICING_DRIFT',...base,ruleA:{venue:'A',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:1,maxOrders:20},ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:1,maxOrders:20},targetNotional:50,driftBpsPerSlice:20,maxSlippagePct:1}
  ];
}
