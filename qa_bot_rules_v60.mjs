import assert from 'node:assert/strict'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
process.env.CS_NO_LISTEN='1'; process.env.CS_STATE_DIR=fs.mkdtempSync(path.join(os.tmpdir(),'csr-'));
let T=Date.UTC(2026,8,21,10,0,0); Date.now=()=>T; const S=await import('./server.mjs'); const st=()=>S.__botTestState();
let n=0; const ok=(c,m)=>{n++;assert(c,m);};
// long Binance / short Bybit. sprd = current same-direction ask/bid spread used for the exit mark (percent)
const row=(o={})=>({id:'futures:BTC:binance:bybit',sym:'BTC',type:'futures',a:{venue:'Binance',venueId:'binance',bid:99.99,ask:100},b:{venue:'Bybit',venueId:'bybit',bid:100.6,ask:100.61},longVenue:'Binance',shortVenue:'Bybit',dir:'x',edge:.6,execGross:.55,execNet:.445,execFee:.105,execSlip:.02,execMaxN:9000,execState:'EXECUTABLE',quoteAgeMs:300,bookAgeMs:400,dataAgeMs:400,persistMs:9000,...o});
const withExit=(sprd,o={})=>row({a:{venue:'Binance',venueId:'binance',bid:100,ask:100.01},b:{venue:'Bybit',venueId:'bybit',bid:100*(1+sprd/100)-0.005,ask:100*(1+sprd/100)},...o}); // S.ask/L.bid-1 = sprd
const fresh=(cfg={})=>S.__botTestReset({maxDailyLossUsd:0,cooldownMs:0,...cfg});
const tick=(rows,feed=true)=>S.botTick({rows,feedHealthy:feed});
const open=()=>st().positions.filter(p=>p.status==='OPEN'), closed=()=>st().positions.filter(p=>p.status==='CLOSED');

// A) every entry gate blocks
fresh(); ok(tick([row()]).opened.length===1,'good row opens'); 
for(const [name,o] of Object.entries({lowNet:{execGross:.3,execNet:.195},lowGross:{execGross:.1},insaneGross:{execGross:9,execNet:8.9},lowPersist:{persistMs:100},staleQuote:{quoteAgeMs:5000},staleBook:{bookAgeMs:5000},highSlip:{execSlip:2},thinDepth:{execMaxN:100},notExec:{execState:'REJECT'},suspect:{suspect:true},noQuotes:{a:null,b:null}})){
  fresh(); tick([row(o)]); ok(open().length===0,`gate ${name} must block entry`);}
fresh({allowedVenues:{bybit:false}}); tick([row()]); ok(open().length===0,'disabled venue blocks');
fresh({marketModes:{futuresFutures:false}}); tick([row()]); ok(open().length===0,'disabled market mode blocks');
fresh(); ok(tick([row()],false).opened.length===0&&tick([row()],false).skipped.FEED_UNHEALTHY>0,'no entry while feed unhealthy');
// B) economics: entry at the bare minimum net must NOT be a guaranteed loser and immediate round trip must not book profit
fresh(); tick([row({execGross:.31,execNet:.205})]); ok(open().length===0,'entry whose best case cannot beat costs is refused');
fresh(); tick([row()]); const p0=open()[0]; ok(p0.expectedPnlPct>=Math.max(.08,.05),'expected PnL recorded');
T+=2000; const rIn=row(); // immediately after entry, same quotes: closing now must lose (fees+spread)
const mk=S.markExitGross(p0,rIn),pnlNow=S.positionPnlPct(p0,mk,p0.feePct); ok(pnlNow<0,`instant round trip must lose, got ${pnlNow}`); ok(tick([rIn]).closed.length===0,'no instant stop-out after entry');
// C) take profit: spread converges -> closes MARKED with profit matching formula
T+=60000; const conv=withExit(.02); const out=tick([conv]); ok(out.closed[0]?.reason==='TAKE_PROFIT'&&out.closed[0].valued,'take profit when converged');
const c=closed()[0]; const expect=c.notional*(c.entryGross-c.exitGross-2*c.feePct)/100; ok(Math.abs(c.realizedPnl-expect)<1e-9&&c.realizedPnl>0,'TP pnl formula and sign');
// D) stop loss: spread widens against us beyond floor
fresh(); tick([row()]); T+=5000; const sl=tick([withExit(.85)]); ok(sl.closed[0]?.reason==='STOP_LOSS',`stop loss expected, got ${JSON.stringify(sl.closed)}`); ok(closed()[0].realizedPnl<0,'SL loses');
// E) hold timeout / stale / gone / data loss conservative closes
fresh(); tick([row()]); T+=31*60000; ok(tick([withExit(.30)]).closed[0]?.reason==='MAX_HOLD','max hold');
fresh(); tick([row()]); T+=3000; ok(tick([row({quoteAgeMs:45000})]).closed[0]?.reason==='STALE','stale mark closes');
{const c1=closed()[0]; ok(c1.exitValuation==='UNVALUED_CONSERVATIVE'&&c1.realizedPnl<0,'unvalued exit is a conservative loss');
 const expLoss=-c1.notional*(2*c1.feePct+c1.exitCostPct)/100; ok(Math.abs(c1.realizedPnl-expLoss)<1e-9,'unvalued exit = fees + exit cost');}
fresh(); tick([row()]); T+=3000; ok(tick([]).closed[0]?.reason==='OPPORTUNITY_GONE','vanished row');
fresh(); tick([row()]); T+=3000; const dl=tick([row()],false); ok(dl.closed[0]?.reason==='DATA_LOSS'&&open().length===0,'data loss flattens'); 
// F) cooldown, one position per opId, capacity
fresh({cooldownMs:60000}); tick([row()]); T+=1000; tick([withExit(.02)]); ok(closed().length===1,'closed'); T+=2000; ok(tick([row()]).opened.length===0,'cooldown blocks re-entry'); T+=61000; ok(tick([row()]).opened.length===1,'re-entry after cooldown');
fresh(); const many=Array.from({length:15},(_,i)=>row({id:'futures:S'+i+':binance:bybit',sym:'S'+i})); tick(many); tick(many); const eff=S.botEffective(st().config);
ok(open().length<=st().config.maxOpen,'maxOpen'); ok(open().reduce((a,x)=>a+x.notional,0)<=eff.maxTotal+1e-9,'max total notional'); ok(open().reduce((a,x)=>a+x.capitalUsed,0)<=eff.capital+1e-9,'capital budget'); ok(new Set(open().map(x=>x.opId)).size===open().length,'no duplicate opId');
// G) loss streak pause + daily loss guard
fresh({maxConsecLosses:3,lossPauseMin:10}); for(let i=0;i<3;i++){const id='futures:L'+i+':binance:bybit';tick([row({id,sym:'L'+i})]);T+=3000;tick([withExit(.95,{id,sym:'L'+i})]);T+=1000;}
ok(closed().length===3&&closed().every(x=>x.realizedPnl<0),'three losers'); ok(st().pausedUntil>Date.now(),'paused after streak'); ok(tick([row({id:'futures:Z:binance:bybit',sym:'Z'})]).skipped.LOSS_STREAK_PAUSE>0,'pause blocks entry'); T+=11*60000; ok(tick([row({id:'futures:Z:binance:bybit',sym:'Z'})]).opened.length===1,'trading resumes after pause');
fresh({maxDailyLossUsd:5}); {const id='futures:D:binance:bybit';tick([row({id,sym:'D'})]);T+=3000;tick([withExit(1.0,{id,sym:'D'})]);}
ok(closed()[0].realizedPnl<0,'loss booked'); const lossUsd=-closed()[0].realizedPnl; fresh({maxDailyLossUsd:lossUsd*0.5}); {const id='futures:D:binance:bybit';tick([row({id,sym:'D'})]);T+=3000;tick([withExit(1.0,{id,sym:'D'})]);T+=1000;ok(tick([row({id:'futures:E:binance:bybit',sym:'E'})]).skipped.DAILY_LOSS_GUARD>0,'daily loss guard blocks');}
// H) config garbage normalises to safe numbers
const g=S.normalizeBotConfig({maxOpen:'abc',capitalUsd:-5,leverage:0,takeProfitNetPct:'x',stopLossNetPct:5,mode:'live',running:true}); ok(g.mode==='paper','never live'); ok(g.maxOpen>=1&&g.capitalUsd>=0&&g.leverage>=1&&g.takeProfitNetPct>0&&g.stopLossNetPct<0,'normalised');
// I) garbage rows never throw
fresh(); for(const bad of [[null],[{}],[{id:'x'}],[{id:'x',execState:'EXECUTABLE'}],[{id:'y',execState:'EXECUTABLE',execNet:NaN,execGross:Infinity,a:{bid:NaN}}]]){tick(bad);} ok(true,'garbage ok');
// J) one exposure per underlying: same symbol on another venue pair/market type must not stack
fresh(); tick([row(),row({id:'futures:BTC:binance:okx'}),row({id:'spot:BTC:binance:bybit',type:'spot'})]); ok(open().length===1,`maxPerSymbol=1 must hold, got ${open().length}`);
fresh({maxPerSymbol:2}); tick([row(),row({id:'futures:BTC:binance:okx'}),row({id:'spot:BTC:binance:bybit',type:'spot'})]); ok(open().length===2,'maxPerSymbol=2 allows two');
// K) diagnostics accumulator: reasons for not trading must be visible and must reset on restart
fresh();
const nearMissRow=row({execGross:.265,execNet:.16}); // below default minNetExec(.2) -> GATES, but a genuine near-miss worth surfacing
tick([row({id:'futures:ETH:binance:bybit',sym:'ETH',execState:'REJECT'}),nearMissRow]);
{const d=st().tickDiag; ok(d&&d.rowsReceived===2&&d.executableRows===1,'tickDiag counts rows/executable'); ok(d.skippedSinceStart.NOT_EXECUTABLE===1&&d.skippedSinceStart.GATES===1,'tickDiag attributes skip reasons'); ok(d.nearMissTopNet.some(x=>x.sym==='BTC'),'near-miss list includes the qualifying-but-rejected row');}
T+=2000; tick([nearMissRow]);
ok(st().tickDiag.skippedSinceStart.GATES===2,'tickDiag accumulates across ticks');
S.__botTestReset(); ok(st().tickDiag===null||st().tickDiag===undefined,'tickDiag clears on a fresh reset/start');
console.log(`bot rules: ${n} checks PASS`);
