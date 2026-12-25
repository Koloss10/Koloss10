function num(v,d=0){const n=Number(v);return Number.isFinite(n)?n:d;}
export function simulateOrderLifecycle({orderId,symbol,side='BUY',type='IOC_LIMIT',requestedQty=0,limitPrice=null,book=[],feePct=0,fillPct=100,latencyMs=0,requotes=0,maxRequotes=0,step=0.001,slippageBudgetPct=.2}={}){
  const qty=Math.max(0,num(requestedQty));
  const targetPct=Math.max(0,Math.min(100,num(fillPct,100)));
  const lifecycle=[]; const push=(state,extra={})=>lifecycle.push({state,ts:Date.now()+lifecycle.length,orderId,...extra});
  push('CREATED',{requestedQty:qty,type,side,limitPrice});
  push('ACK',{latencyMs});
  let filled=qty*targetPct/100;
  const top=Array.isArray(book)&&book.length?num(book[0]?.[0]):null;
  if(type==='FOK_LIMIT' && targetPct<99.999){push('REJECTED',{reason:'FOK_NOT_FULL'});return {status:'REJECTED',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  if(type==='LIMIT'&&limitPrice!=null&&top!=null){
    const crosses=side==='BUY'?Number(limitPrice)>=top:Number(limitPrice)<=top;
    if(!crosses && targetPct<100){push('RESTING',{reason:'LIMIT_NOT_CROSSING'});return {status:'RESTING',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  }
  if(type==='IOC_LIMIT'&&limitPrice!=null&&top!=null){
    const crosses=side==='BUY'?Number(limitPrice)>=top:Number(limitPrice)<=top;
    if(!crosses){push('CANCELED',{reason:'IOC_NOT_CROSSING'});return {status:'CANCELED',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  }
  if(requotes>maxRequotes){push('REJECTED',{reason:'MAX_REQUOTES'});return {status:'REJECTED',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  const levels=Array.isArray(book)?book:[]; let remain=filled,cost=0,got=0;
  const lim=limitPrice!=null&&type!=='MARKET'?Number(limitPrice):null;
  const budgetPx=(type==='MARKET'&&top!=null&&slippageBudgetPct>0)?(side==='BUY'?top*(1+slippageBudgetPct/100):top*(1-slippageBudgetPct/100)):null;
  for(const [p,q] of levels){const px=num(p),sz=num(q);if(!(px>0&&sz>0)||remain<=0)continue;
    if(lim!=null&&(side==='BUY'?px>lim:px<lim))break;            // never fill through the limit price
    if(budgetPx!=null&&(side==='BUY'?px>budgetPx:px<budgetPx))break; // protective cap for MARKET
    const take=Math.min(remain,sz);cost+=take*px;got+=take;remain-=take;}
  if(type==='FOK_LIMIT'&&got<qty-1e-12){push('REJECTED',{reason:'FOK_INSUFFICIENT_DEPTH'});return {status:'REJECTED',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  if(got<=0){push('REJECTED',{reason:'NO_LIQUIDITY'});return {status:'REJECTED',requestedQty:qty,filledQty:0,residualQty:qty,avgPrice:null,feesUsd:0,lifecycle};}
  if(got<qty){push('PARTIAL',{filledQty:got,residualQty:Math.max(0,qty-got)});} else push('FILLED',{filledQty:got});
  const avg=cost/got; const fees=cost*Math.max(0,num(feePct))/100;
  if(type==='IOC_LIMIT'&&got<qty)push('CANCELED',{reason:'IOC_REMAINDER',residualQty:qty-got});
  return {status:got>=qty-1e-12?'FILLED':'PARTIAL',requestedQty:qty,filledQty:got,residualQty:Math.max(0,qty-got),avgPrice:avg,feesUsd:fees,topPrice:top,slippageVsTopPct:top?Math.abs(avg/top-1)*100:null,lifecycle};
}

export function reconcileTwoLegs(a,b,step=0.001){
  const qa=Math.max(0,num(a?.filledQty)), qb=Math.max(0,num(b?.filledQty));
  const matched=Math.floor(Math.min(qa,qb)/step+1e-9)*step;
  const residualA=Math.max(0,qa-matched), residualB=Math.max(0,qb-matched);
  return {matchedQty:matched,residualA,residualB,hedgeRequired:residualA>step/2||residualB>step/2,fullyHedged:residualA<=step/2&&residualB<=step/2};
}
