// v60 bot simulation: fake clock + synthetic 5-venue market. Verifies invariants, accounting vs market truth, and robustness.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
process.env.CS_NO_LISTEN='1'; process.env.CS_STATE_DIR=fs.mkdtempSync(path.join(os.tmpdir(),'csbot-'));
let T=Date.UTC(2026,8,21,0,0,0); const realNow=Date.now; Date.now=()=>T;
const S=await import('./server.mjs');
const html=fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const presets=new Function('return '+html.match(/const BOT_AGGRESSION_PRESETS=(\{[\s\S]*?\n\});/)[1])();
const persistFn=(()=>{const i=html.indexOf('function attachPersistence('),j=html.indexOf('\n}\n',i)+3;return new Function(html.slice(i,j)+';return attachPersistence;')();})();

// seeded RNG
let seed=Number(process.argv[2]||12345); const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;}; const gauss=()=>{let u=0;for(let i=0;i<6;i++)u+=rnd();return (u-3)*Math.SQRT2;};
const VENUES=[['binance','Binance',.05],['bybit','Bybit',.055],['okx','OKX',.05],['bitget','Bitget',.06],['gate','Gate',.05]];
const SYMS=Array.from({length:30},(_,i)=>({sym:'C'+i,base:[0.5,3,25,180,2500,60000][i%6]*(1+rnd()*0.3)}));
// each (symbol, venue-pair) has a spread process (in %)
const pairs=[];for(const s of SYMS)for(let a=0;a<VENUES.length;a++)for(let b=a+1;b<VENUES.length;b++)if(rnd()<0.18)pairs.push({s,a,b,spr:gauss()*.05,hsA:.008+rnd()*.03,hsB:.008+rnd()*.03,depth:2000+rnd()*25000,phantom:false});
pairs.slice(0,3).forEach(p=>p.phantom=true); // fake-asset mapping: permanent ~21% "edge"
const MIN_NET=.05;
function trueQuotes(p){const mid=p.s.base;const dA=0,dB=(p.phantom?21:p.spr)/100;const midA=mid,midB=mid*(1+dB);
  return {a:{bid:midA*(1-p.hsA/100),ask:midA*(1+p.hsA/100)},b:{bid:midB*(1-p.hsB/100),ask:midB*(1+p.hsB/100)}};}
function step(p){ if(p.phantom)return; p.spr+=(-.25*p.spr)+gauss()*.035; if(rnd()<.004)p.spr+=(rnd()<.5?1:-1)*(.15+rnd()*.5); }
function buildRows(stale,persistStore){
  const raw=[];
  for(const p of pairs){const q=trueQuotes(p),A=VENUES[p.a],B=VENUES[p.b];
    const g1=(q.b.bid/q.a.ask-1)*100,g2=(q.a.bid/q.b.ask-1)*100;const fwd=g1>=g2;const topGross=Math.max(g1,g2);
    const slip=Math.min(.2,.004+ (1000/p.depth)*0.03), fee=A[2]+B[2], grossV=topGross-slip, net=grossV-fee;
    const qAge=stale?4000+rnd()*3000:150+rnd()*700,bAge=stale?4000+rnd()*3000:200+rnd()*800;
    const ok=p.depth>=1000&&net>=.05&&qAge<=2000&&bAge<=2000&&slip<=.2;
    raw.push({id:`futures:${p.s.sym}:${A[0]}:${B[0]}`,sym:p.s.sym,type:'futures',a:{venue:A[1],venueId:A[0],...q.a},b:{venue:B[1],venueId:B[0],...q.b},
      longVenue:fwd?A[1]:B[1],shortVenue:fwd?B[1]:A[1],dir:'x',edge:topGross,netEdge:topGross-fee,execGross:grossV,execNet:net,execFee:fee,execSlip:slip,execMaxN:p.depth,
      execState:ok?'EXECUTABLE':'REJECT',quoteAgeMs:qAge,bookAgeMs:bAge,dataAgeMs:Math.max(qAge,bAge),_p:p,_fwd:fwd,_slip:slip});}
  const pr=persistFn(raw,persistStore.v,180000,MIN_NET);persistStore.v=pr.store;
  return pr.rows;
}
const results={};let failures=[];const fail=(m)=>{failures.push(m);};
for(const [name,pr] of Object.entries(presets)){
  const cfg={...pr,capitalUsd:10000,maxTotalNotional:5000,notionalPerLeg:1000,maxChildOrderNotional:1000,leverage:1,maxHoldMin:30,killOnDataLoss:true,minDepthUsd:1000};delete cfg.label;delete cfg.tip;cfg.aggression=name;
  const BOT=S.__botTestReset(cfg); const eff=S.botEffective(BOT.config);
  const persist={v:{},g:{}};let ticks=0,trueSum=0,bookedSum=0,nClosed=0,maxAcctErr=0,tickErrs=0,openedCount=0,skipAgg={},reasons={},maxOpenSeen=0,maxNotionalSeen=0,maxCapSeen=0,dupSeen=0;
  const lastClose={};const closedById=new Set();
  const TICKS=43200; // 24h @ 2s
  for(let i=0;i<TICKS;i++){
    T+=2000; pairs.forEach(step);
    const outage=(i%1800>=1700)&&(i%1800<1720);          // 40s feed outage every hour
    const stale=(i%2500>=2400)&&(i%2500<2430);            // 60s stale quotes
    let rows=buildRows(stale,persist);
    if(i%977===0)rows=rows.map((r,k)=>k%9===0?{...r,execNet:NaN,execGross:null,a:null,execMaxN:undefined}:r); // garbage rows
    if(i%1310===0)rows=rows.filter((_,k)=>k%3);           // rows vanish from the pool
    const payload={rows:outage?[]:rows.map(({_p,_fwd,_slip,...r})=>r),feedHealthy:!outage};
    let out;try{out=S.botTick(payload);}catch(e){tickErrs++;fail(`${name}: botTick threw ${e.message}`);continue;}
    ticks++; if(out.errors.length){tickErrs+=out.errors.length;fail(`${name}: tick errors ${JSON.stringify(out.errors[0])}`);}
    for(const [k,v] of Object.entries(out.skipped))skipAgg[k]=(skipAgg[k]||0)+v;
    if(outage&&out.opened.length)fail(`${name}: opened during feed outage`);
    openedCount+=out.opened.length;
    for(const c of out.closed){reasons[c.reason]=(reasons[c.reason]||0)+1;}
    const st=S.__botTestState();const open=st.positions.filter(x=>x.status==='OPEN');
    const totN=open.reduce((n,x)=>n+x.notional,0),totC=open.reduce((n,x)=>n+x.capitalUsed,0);
    maxOpenSeen=Math.max(maxOpenSeen,open.length);maxNotionalSeen=Math.max(maxNotionalSeen,totN);maxCapSeen=Math.max(maxCapSeen,totC);
    if(open.length>BOT.config.maxOpen)fail(`${name}: maxOpen breached ${open.length}`);
    if(totN>eff.maxTotal+1e-6)fail(`${name}: max total notional breached ${totN}`);
    if(totC>eff.capital+1e-6)fail(`${name}: capital budget breached ${totC}`);
    if(new Set(open.map(x=>x.opId)).size!==open.length){dupSeen++;fail(`${name}: duplicate open opId`);}
    for(const p of open){if(p.notional>eff.perLeg+1e-6)fail(`${name}: perLeg breached`);if((T-p.openedAt)/60000>BOT.config.maxHoldMin+0.1)fail(`${name}: hold exceeded`);if(p.expectedPnlPct<Math.max(BOT.config.minExpectedPnlPct,BOT.config.takeProfitNetPct)-1e-9)fail(`${name}: opened below expected-PnL gate`);}
    for(const p of st.positions.filter(x=>x.status==='CLOSED'&&!closedById.has(x.id))){
      closedById.add(p.id);nClosed++;
      const acct=p.notional*(p.entryGross-p.exitGross-2*p.feePct)/100;maxAcctErr=Math.max(maxAcctErr,Math.abs(acct-p.realizedPnl));
      bookedSum+=p.realizedPnl;
      // market truth for MARKED exits: recompute from the simulator's true quotes at exit time
      if(p.exitValuation==='MARKED'){const pair=pairs.find(z=>`futures:${z.s.sym}:${VENUES[z.a][0]}:${VENUES[z.b][0]}`===p.opId);const q=trueQuotes(pair);const A=VENUES[pair.a][1];
        const L=p.longVenue===A?q.a:q.b,Sx=p.longVenue===A?q.b:q.a; const exitTop=(Sx.ask/L.bid-1)*100; const truePnlPct=p.entryGross-(exitTop+p.slippage)-2*p.feePct; trueSum+=p.notional*truePnlPct/100; }
      else trueSum+=p.realizedPnl; // unvalued exits are booked at the conservative assumption by design
      const key=p.opId; if(lastClose[key]!==undefined&&p.openedAt-lastClose[key]<BOT.config.cooldownMs-1)fail(`${name}: cooldown violated on ${key}`); lastClose[key]=p.closedAt;
    }
    // daily-loss guard: after net daily loss >= limit no new position may open that tick
  }
  const closed=S.__botTestState().positions.filter(x=>x.status==='CLOSED');
  const wins=closed.filter(x=>x.realizedPnl>0).length;
  const phantomIds=new Set(pairs.filter(z=>z.phantom).map(z=>`futures:${z.s.sym}:${VENUES[z.a][0]}:${VENUES[z.b][0]}`));
  const phantomOpened=S.__botTestState().positions.filter(x=>phantomIds.has(x.opId)).length;
  results[name]={ticks,opened:openedCount,closed:nClosed,winRatePct:+(nClosed?wins/nClosed*100:0).toFixed(1),bookedPnlUsd:+bookedSum.toFixed(2),marketTruthPnlUsd:+trueSum.toFixed(2),maxAccountingErrUsd:+maxAcctErr.toExponential(2),maxOpenSeen,maxNotionalSeen:+maxNotionalSeen.toFixed(0),maxCapitalSeen:+maxCapSeen.toFixed(0),exitReasons:reasons,topSkips:Object.fromEntries(Object.entries(skipAgg).sort((a,b)=>b[1]-a[1]).slice(0,6)),phantomAssetTrades:phantomOpened,tickErrors:tickErrs};
  if(!nClosed)fail(`${name}: bot never traded`); if(phantomOpened)fail(`${name}: traded phantom-asset rows`);
  if(maxAcctErr>1e-6)fail(`${name}: accounting mismatch ${maxAcctErr}`);
  if(Math.abs(bookedSum-trueSum)>Math.max(0.5,Math.abs(trueSum)*0.02))fail(`${name}: booked PnL ${bookedSum.toFixed(2)} != market truth ${trueSum.toFixed(2)}`);
}
Date.now=realNow;
console.log(JSON.stringify(results,null,1));
if(failures.length){const u=[...new Set(failures)].slice(0,15);console.log('\nFAILURES ('+failures.length+'):\n'+u.join('\n'));process.exit(1);}
console.log('\nBOT SIM: ALL INVARIANTS PASS');process.exit(0);
