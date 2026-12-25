// Functional + fuzz test of the screener's pure core, extracted straight from the shipped HTML.
import fs from 'node:fs'; import assert from 'node:assert/strict';
const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const js=[...html.matchAll(/<script([^>]*)>([\s\S]*?)<\/script>/g)].map(m=>m[2]).sort((a,b)=>b.length-a.length)[0];
function grab(name){const i=js.indexOf('function '+name+'(');assert(i>=0,'missing '+name);let d=0,k=js.indexOf('{',i);for(let j=k;j<js.length;j++){if(js[j]==='{')d++;else if(js[j]==='}'){d--;if(d===0)return js.slice(i,j+1);}}}
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const api=new Function('clamp',['walkBook','maxNotional','analyzeBook','attachPersistence','crossExitCost','crossScore'].map(grab).join('\n')+';return {walkBook,maxNotional,analyzeBook,attachPersistence,crossExitCost,crossScore};')(clamp);
let seed=777;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
const mkBook=()=>{let p=10**(rnd()*5-1);const bids=[],asks=[];let b=p*(1-rnd()*.001),a=p*(1+rnd()*.001);const n=5+Math.floor(rnd()*80);
  for(let i=0;i<n;i++){bids.push([b,rnd()*50*(1+i)/p*100+0.01]);asks.push([a,rnd()*50*(1+i)/p*100+0.01]);b*=1-rnd()*.0008;a*=1+rnd()*.0008;}return{bids,asks};};
let checks=0;const ok=(c,m)=>{checks++;assert(c,m);};
for(let t=0;t<20000;t++){
  const bk=mkBook(),notional=10**(1+rnd()*5),maxSlip=.01+rnd()*.5;
  const an=api.analyzeBook(bk,notional,maxSlip);
  ok(an&&Number.isFinite(an.mid),'analyze finite');
  const w=api.walkBook(bk.asks,notional);
  ok(Math.abs(w.filled+w.unfilled-notional)<=1e-6*notional+1e-9,'filled+unfilled=notional');
  if(w.vwap){ok(w.vwap>=bk.asks[0][0]*(1-1e-12),'buy vwap >= best ask');ok(w.vwap<=w.worst*(1+1e-12),'vwap <= worst level');}
  const s=api.walkBook(bk.bids,notional);if(s.vwap)ok(s.vwap<=bk.bids[0][0]*(1+1e-12),'sell vwap <= best bid');
  const w2=api.walkBook(bk.asks,notional*2);if(w.vwap&&w2.vwap&&w.unfilled===0&&w2.unfilled===0)ok(w2.vwap>=w.vwap*(1-1e-12),'vwap monotone in size');
  // maxNotional really respects the slippage cap (measured against mid)
  for(const [side,lv] of [['ask',bk.asks],['bid',bk.bids]]){
    const mx=api.maxNotional(lv,an.mid,maxSlip,side);ok(Number.isFinite(mx)&&mx>=0,'maxNotional finite');
    if(mx>1){const r=api.walkBook(lv,mx);const slip=side==='ask'?(r.vwap-an.mid)/an.mid*100:(an.mid-r.vwap)/an.mid*100;ok(slip<=maxSlip*(1+1e-6)+1e-9,`maxNotional breaches cap: ${slip} > ${maxSlip}`);}
  }
}
// garbage in -> no throw, null out
for(const bad of [null,undefined,{},{bids:[],asks:[]},{bids:[[1,1]],asks:[]},{bids:[[NaN,1]],asks:[[1,NaN]]}]){let r;try{r=api.analyzeBook(bad,1000,.1);}catch(e){assert.fail('analyzeBook threw on '+JSON.stringify(bad));}ok(r===null||typeof r==='object','garbage handled');}
// persistence + suspect + score fuzz
let store={},T=1e12;const RN=Date.now;Date.now=()=>T;
for(let i=0;i<3000;i++){T+=2000;const rows=[];for(let k=0;k<20;k++){const junk=rnd()<.1;rows.push({id:'r'+k,execNet:junk?(rnd()<.5?NaN:undefined):(rnd()-.6)*.6,edge:k===0?21:(junk?null:rnd()*.6),volume:junk?undefined:rnd()*1e7,a:junk?null:{bid:1,ask:1.001},b:{bid:1,ask:1.001}});}
  let res;try{res=api.attachPersistence(rows,store,180000,.05);}catch(e){assert.fail('attachPersistence threw '+e.message);}store=res.store;
  for(const r of res.rows){ok(Number.isFinite(r.persistMs)&&r.persistMs>=0,'persistMs sane');ok(r.persistPct>=0&&r.persistPct<=100,'persistPct sane');if(r.score!==undefined)ok(Number.isFinite(r.score),'score finite');}
  if(i>30)ok(res.rows[0].suspect===true&&res.rows[0].score===0,'21% edge must be quarantined');
  if(i>30)ok(res.rows.slice(1).every(r=>!r.suspect),'normal rows must not be flagged');
  ok(Object.keys(store).length<=20,'store does not grow');
}
// shared store across categories (this is how the app calls it): history of one category must survive calls for another
{let st={},t=2e12;const R=Date.now;Date.now=()=>t;let last;for(let i=0;i<8;i++){t+=2000;for(const cat of ['spot','futures','futuresSpot']){const r=api.attachPersistence([{id:cat+':X',execNet:.3,edge:.4}],st,180000,.05);st=r.store;if(cat==='spot')last=r.rows[0];}}
 Date.now=R;ok(last.persistMs>=12000,'persistence must accumulate across categories sharing one store, got '+last.persistMs);ok(Object.keys(st).length===3,'other categories kept');}
Date.now=RN;
ok(api.crossExitCost({a:{bid:100,ask:100.02},b:{bid:100,ask:100.02}},.01)>0.01,'exit cost includes spreads');
ok(api.crossExitCost({},NaN)===0,'exit cost NaN-safe');
console.log(`screener core: ${checks} checks PASS (20000 random books, 3000 persistence ticks)`);
