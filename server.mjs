import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { planExecution, simulatePartialFill, plannerScenarioMatrix } from './execution_planner.mjs';
import { adapterCatalog, adapterHealth } from './exchange_adapters.mjs';
import { simulateOrderLifecycle, reconcileTwoLegs } from './order_lifecycle.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function loadDotEnv(file=path.join(__dirname,'.env')) {
  if (!fs.existsSync(file)) return;
  for (const raw of fs.readFileSync(file,'utf8').split(/\r?\n/)) {
    const line=raw.trim();
    if(!line||line.startsWith('#')) continue;
    const i=line.indexOf('=');
    if(i<1) continue;
    const key=line.slice(0,i).trim();
    let value=line.slice(i+1).trim();
    if((value.startsWith('"')&&value.endsWith('"'))||(value.startsWith("'")&&value.endsWith("'"))) value=value.slice(1,-1);
    if(process.env[key]==null) process.env[key]=value;
  }
}
loadDotEnv();

const PORT=Number(process.env.PORT||8787);
const HOST=process.env.HOST||'127.0.0.1';
const MODEL=process.env.OPENAI_MODEL||'gpt-5';
const ENGINE_VERSION='v63.0 GLOBAL ARBITRAGE ENGINE · OKAVO BRIDGE';
const BUILD_ID='v63.0-20261226-app-install';
const TRANSCRIBE_MODEL=process.env.OPENAI_TRANSCRIBE_MODEL||'gpt-4o-mini-transcribe';
const HTML_CANDIDATES=['crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html'];
const VENDOR_FILES=new Set(['react.production.min.js','react-dom.production.min.js','chart.umd.js','supabase.js']);
const APP_FILES=new Set(['okavo-auth.js','okavo-carry.js','okavo-fonts.js','okavo-look.js']);
// опис програми й значки (встановлення як програми з браузера)
const PWA_FILES=Object.freeze({'manifest.webmanifest':'application/manifest+json; charset=utf-8','icon.svg':'image/svg+xml','icon-192.png':'image/png','icon-512.png':'image/png'});
const HTML=HTML_CANDIDATES.map(f=>path.join(__dirname,f)).find(f=>fs.existsSync(f));
if(!HTML) throw new Error('SCREENER_HTML_MISSING: '+HTML_CANDIDATES.join(', '));
const STATE_DIR=process.env.CS_STATE_DIR||__dirname;
const LAB_STATE_FILE=path.join(STATE_DIR,'lab_state_v56.json');
const MAX_BODY=12*1024*1024;
const LIVE_ORDER_ENABLED=false;
const startedAt=Date.now();
const LAB_DEFAULT={version:8,mode:'market-data-lab',startedAt:Date.now(),updatedAt:Date.now(),snapshots:[],runs:[],events:[],metrics:{totalRows:0,totalExec:0,avgExecNetPct:null,stateCounts:{},reasonCounts:{},snapshots:0}};
function deriveLabMetrics(lab){
  const m={totalRows:0,totalExec:0,execNetSum:0,execNetCount:0,stateCounts:{},reasonCounts:{},snapshots:Array.isArray(lab.snapshots)?lab.snapshots.length:0};
  for(const snap of (lab.snapshots||[])){
    for(const r of (snap.rows||[])){
      m.totalRows++;
      const st=String(r.execState||'EMPTY')||'EMPTY'; m.stateCounts[st]=(m.stateCounts[st]||0)+1;
      const rs=String(r.execReason||'')||'—'; if(rs!=='—')m.reasonCounts[rs]=(m.reasonCounts[rs]||0)+1;
      const evidenceBacked = st==='EXECUTABLE' && Number.isFinite(Number(r.execNet)) && Number.isFinite(Number(r.bookAgeMs)) && Number(r.execMaxN)>0 && (r.execEvidenceSource==='live-book'||r.execEvidenceSource==='evidence');
      if(evidenceBacked){m.totalExec++; m.execNetSum+=Number(r.execNet);m.execNetCount++;}
    }
  }
  return {totalRows:m.totalRows,totalExec:m.totalExec,avgExecNetPct:m.execNetCount?m.execNetSum/m.execNetCount:null,stateCounts:m.stateCounts,reasonCounts:m.reasonCounts,snapshots:m.snapshots};
}
function loadLab(){
  for(const file of [LAB_STATE_FILE,path.join(__dirname,'lab_state_v54_2.json'),path.join(__dirname,'lab_state_v54_1.json'),path.join(__dirname,'lab_state_v54.json'),path.join(__dirname,'lab_state_v53_1.json'),path.join(__dirname,'lab_state_v53.json'),path.join(__dirname,'lab_state_v52.json'),path.join(__dirname,'lab_state_v49.json'),path.join(__dirname,'lab_state_v48.json'),path.join(__dirname,'lab_state_v46.json'),path.join(__dirname,'lab_state_v45_2.json')]){
    try{
      if(!fs.existsSync(file))continue;
      const x=JSON.parse(fs.readFileSync(file,'utf8'));
      const lab={...LAB_DEFAULT,...x,version:8,snapshots:Array.isArray(x.snapshots)?x.snapshots:[],runs:Array.isArray(x.runs)?x.runs:[],events:Array.isArray(x.events)?x.events:[]};
      lab.metrics=deriveLabMetrics(lab); return lab;
    }catch(e){console.error('LAB_STATE_READ',file,e.message)}
  }
  return {...LAB_DEFAULT};
}
function atomicWrite(file,text){const tmp=file+'.tmp';fs.writeFileSync(tmp,text,'utf8');fs.renameSync(tmp,file);}
const _debounce={};function debouncedWrite(file,getText,ms=1500){if(_debounce[file])return;_debounce[file]=setTimeout(()=>{delete _debounce[file];try{atomicWrite(file,getText());}catch(e){console.error('STATE_WRITE',file,e.message)}},ms);_debounce[file].unref?.();}
function flushWrites(){for(const f of Object.keys(_debounce)){clearTimeout(_debounce[f]);delete _debounce[f];}try{atomicWrite(LAB_STATE_FILE,JSON.stringify(LAB));}catch(_){}try{atomicWrite(BOT_STATE_FILE_V56,JSON.stringify(BOT));}catch(_){}}
process.on('SIGINT',()=>{flushWrites();process.exit(0)});process.on('SIGTERM',()=>{flushWrites();process.exit(0)});
let LAB=loadLab();
function saveLab(){LAB.updatedAt=Date.now();debouncedWrite(LAB_STATE_FILE,()=>JSON.stringify(LAB),2000);}
function labSnapshot(){
  const metrics=LAB.metrics||deriveLabMetrics(LAB);
  const recent=LAB.snapshots.slice(-80).map(s=>({id:s.id,ts:s.ts,meta:s.meta||{},evidence:Boolean(s.evidence?.capturedBooks)}));
  return {version:LAB.version,mode:LAB.mode,startedAt:LAB.startedAt,updatedAt:LAB.updatedAt,metrics,latest:LAB.snapshots[LAB.snapshots.length-1]?{id:LAB.snapshots[LAB.snapshots.length-1].id,ts:LAB.snapshots[LAB.snapshots.length-1].ts,meta:LAB.snapshots[LAB.snapshots.length-1].meta||{},evidence:Boolean(LAB.snapshots[LAB.snapshots.length-1].evidence?.capturedBooks)}:null,snapshots:recent,runs:LAB.runs.slice(-50),events:LAB.events.slice(-100)};
}
function labEvent(type,data={}){LAB.events=[...LAB.events,{type,ts:Date.now(),...data}].slice(-500);saveLab();}
function sanitizeLabRow(r,type){
  if(!r||!r.sym)return null;
  const a=r.a||{},b=r.b||{};
  return {
    id:String(r.id||''),type:String(type||r.type||''),sym:String(r.sym||''),full:String(r.full||r.sym||''),
    longVenue:String(r.longVenue||r.buyVenue||''),shortVenue:String(r.shortVenue||r.sellVenue||''),
    aVenueId:String(a.venueId||''),bVenueId:String(b.venueId||''),aVenue:String(a.venue||''),bVenue:String(b.venue||''),
    aMarketSym:String(a.marketSym||''),bMarketSym:String(b.marketSym||''),
    aBid:Number.isFinite(Number(a.bid))?Number(a.bid):null,aAsk:Number.isFinite(Number(a.ask))?Number(a.ask):null,
    bBid:Number.isFinite(Number(b.bid))?Number(b.bid):null,bAsk:Number.isFinite(Number(b.ask))?Number(b.ask):null,
    aTs:Number(a.ts||r.ts||Date.now()),bTs:Number(b.ts||r.ts||Date.now()),
    dir:String(r.dir||''),edge:Number(r.edge||0),netEdge:Number(r.netEdge??r.edge??0),
    execGross:r.execGross==null?null:Number(r.execGross),execNet:r.execNet==null?null:Number(r.execNet),
    execSlip:r.execSlip==null?null:Number(r.execSlip),execFee:r.execFee==null?null:Number(r.execFee),execMaxN:r.execMaxN==null?null:Number(r.execMaxN),
    execState:String(r.execState||''),execReason:String(r.execReason||''),execEvidenceSource:String(r.execEvidenceSource||''),quoteAgeMs:r.quoteAgeMs==null?null:Number(r.quoteAgeMs),bookAgeMs:r.bookAgeMs==null?null:Number(r.bookAgeMs),persistMs:Number(r.persistMs||0),persistPct:Number(r.persistPct||0),dataAgeMs:Number(r.dataAgeMs||0),
    volume:Number(r.volume||0),score:Number(r.score||0),ts:Number(r.ts||Date.now())
  };
}
function sanitizeEvidence(ev){
  if(!ev||typeof ev!=='object')return null;
  const books={};
  const clean=(xs)=>Array.isArray(xs)?xs.slice(0,25).map(x=>[Number(x?.[0]),Number(x?.[1])]).filter(x=>Number.isFinite(x[0])&&x[0]>0&&Number.isFinite(x[1])&&x[1]>0):[];
  const addBook=(key,b,fallbackTs)=>{
    if(!key||!b||books[key]||!Array.isArray(b.bids)||!Array.isArray(b.asks))return;
    const bids=clean(b.bids),asks=clean(b.asks); if(!bids.length||!asks.length)return;
    books[String(key)]={ts:Number(b.ts||fallbackTs||Date.now()),source:String(b.source||'unknown'),bids,asks};
  };
  for(const [key,b] of Object.entries(ev.books||{})) addBook(key,b,ev.ts);
  const rows=[];
  const rowGroups=Array.isArray(ev.rows)?[ev.rows]:Object.values(ev.rows||{});
  for(const arr of rowGroups) for(const r of (Array.isArray(arr)?arr:[])){
    if(rows.length>=24||!r||!r.sym)continue;
    const aBook=r.aBook?{ts:safeNum(r.aBook.ts,ev.ts||Date.now()),source:String(r.aBook.source||'unknown'),bids:clean(r.aBook.bids),asks:clean(r.aBook.asks)}:null;
    const bBook=r.bBook?{ts:safeNum(r.bBook.ts,ev.ts||Date.now()),source:String(r.bBook.source||'unknown'),bids:clean(r.bBook.bids),asks:clean(r.bBook.asks)}:null;
    addBook(`${r.aVenueId||'a'}|${r.aMarketSym||r.sym}|A`,aBook,ev.ts);
    addBook(`${r.bVenueId||'b'}|${r.bMarketSym||r.sym}|B`,bBook,ev.ts);
    rows.push({id:String(r.id||''),sym:String(r.sym||''),full:String(r.full||r.sym||''),type:String(r.type||''),edge:safeNum(r.edge,null),netEdge:safeNum(r.netEdge,null),longVenue:String(r.longVenue||''),shortVenue:String(r.shortVenue||''),aVenueId:String(r.a?.venueId||r.aVenueId||''),bVenueId:String(r.b?.venueId||r.bVenueId||''),aVenue:String(r.a?.venue||r.aVenue||''),bVenue:String(r.b?.venue||r.bVenue||''),aMarketSym:String(r.a?.marketSym||r.aMarketSym||''),bMarketSym:String(r.b?.marketSym||r.bMarketSym||''),aTs:safeNum(r.aTs??r.a?.ts,ev.ts||Date.now()),bTs:safeNum(r.bTs??r.b?.ts,ev.ts||Date.now()),persistMs:safeNum(r.persistMs,0),persistPct:safeNum(r.persistPct,0),volume:safeNum(r.volume,0),aBook,bBook});
  }
  return {schema:'csp.lab.evidence.v2',ts:Number(ev.ts||Date.now()),settings:ev.settings||{},rows,books,capturedBooks:Object.keys(books).length};
}
function vwapFor(levels,notional){
  let remain=Math.max(0,Number(notional)||0),cost=0,qty=0,first=null,last=null;
  for(const [p,q] of Array.isArray(levels)?levels:[]){const px=Number(p),sz=Number(q);if(!(px>0&&sz>0))continue; if(first==null)first=px;const take=Math.min(sz,remain/px);if(!(take>0))break;cost+=take*px;qty+=take;remain-=take*px;last=px;if(remain<=1e-9)break;}
  const filled=cost,avg=qty>0?cost/qty:null;
  return {avg,filled,maxNotional:filled,best:first,slipPct:avg&&first?Math.abs(avg/first-1)*100:null};
}
function feePctFromSettings(settings,id,kind='futures'){const x=Number(settings?.crossFees?.[id]?.[kind]);return Number.isFinite(x)?x:(FEE_TABLE[botVenueId(id)]?.[kind]?.taker??0.05);}
function replayEvidenceRow(row,snapshot,notional,maxSlip){
  const A=row.aBook,B=row.bBook; if(!A||!B||!A.bids?.length||!A.asks?.length||!B.bids?.length||!B.asks?.length)return {...row,execState:'NO_BOOK',execReason:'EVIDENCE_BOOK_MISSING'};
  const dirs=[]; const ab=vwapFor(A.asks,notional),bb=vwapFor(B.bids,notional),ba=vwapFor(B.asks,notional),as=vwapFor(A.bids,notional);
  if(ab.avg&&bb.avg)dirs.push({gross:(bb.avg/ab.avg-1)*100,buy:ab,sell:bb,dir:`↑ ${row.aVenue||row.longVenue||'A'} / ↓ ${row.bVenue||row.shortVenue||'B'}`});
  if(ba.avg&&as.avg)dirs.push({gross:(as.avg/ba.avg-1)*100,buy:ba,sell:as,dir:`↑ ${row.bVenue||row.shortVenue||'B'} / ↓ ${row.aVenue||row.longVenue||'A'}`});
  if(!dirs.length)return {...row,execState:'NO_DEPTH',execReason:'EVIDENCE_DEPTH_MISSING'};
  const best=dirs.sort((a,b)=>b.gross-a.gross)[0]; const [kA,kB]=rowLegKinds({type:row.type});const fee=feePctFromSettings(snapshot.settings,row.aVenueId,kA)+feePctFromSettings(snapshot.settings,row.bVenueId,kB); const slip=(best.buy.slipPct||0)+(best.sell.slipPct||0); const gross=best.gross, net=gross-fee; const maxN=Math.min(best.buy.maxNotional||0,best.sell.maxNotional||0); const quoteAge=Math.max((snapshot.ts||Date.now())-Number(row.aTs||snapshot.ts),(snapshot.ts||Date.now())-Number(row.bTs||snapshot.ts)); const bookAge=Math.max((snapshot.ts||Date.now())-Number(A.ts||snapshot.ts),(snapshot.ts||Date.now())-Number(B.ts||snapshot.ts)); const minAge=Number(snapshot.settings?.decisionMaxAge||2000),minNet=Number(snapshot.settings?.decisionMinNet||0.05); const reasons=[]; if(maxN+0.01<notional)reasons.push(`depth ${maxN.toFixed(0)} < ${notional.toFixed(0)}`); if(slip>maxSlip*2)reasons.push(`slippage ${slip.toFixed(3)}% > ${(maxSlip*2).toFixed(3)}%`); if(Math.max(quoteAge,bookAge)>minAge)reasons.push(`data age ${Math.round(Math.max(quoteAge,bookAge))}ms > ${minAge}ms`); if(net<minNet)reasons.push(`net ${net.toFixed(4)}% < ${minNet.toFixed(4)}%`); if(gross>25)reasons.push('PRICE_SANITY'); const ok=!reasons.length; return {...row,execGross:gross,execNet:net,execSlip:slip,execFee:fee,execMaxN:maxN,execDir:best.dir,quoteAgeMs:quoteAge,bookAgeMs:bookAge,dataAgeMs:Math.max(quoteAge,bookAge),execState:ok?'EXECUTABLE':'REJECT',execReason:ok?'OK':reasons.join(' · ')};
}
function extractLabCandidates(snaps,payload,{includeRejected=true}={}){
  const out=[]; const notional=Math.max(100,Number(payload?.notionalPerLeg)||1000),maxSlip=Math.max(0.001,Number(payload?.maxSlipPct)||0.1);
  for(const s of snaps){
    for(const r of (s.rows||[])){
      const evidenceBacked = r.execState==='EXECUTABLE' && Number.isFinite(Number(r.execNet)) && Number.isFinite(Number(r.bookAgeMs)) && Number(r.execMaxN)>0 && (r.execEvidenceSource==='live-book'||r.execEvidenceSource==='evidence');
      if(evidenceBacked) out.push({...r,_source:'stored-exec-evidence',snapshotId:s.id});
    }
    for(const r of (s.evidence?.rows||[])){
      const rr=replayEvidenceRow(r,s,notional,maxSlip);
      if(includeRejected ? ['EXECUTABLE','REJECT'].includes(rr.execState) : rr.execState==='EXECUTABLE') out.push({...rr,_source:'evidence-replay',snapshotId:s.id});
    }
  }
  return out.slice(-4000);
}
function sanitizeLabSnapshot(payload){
  const now=Date.now(), rows=[];
  for(const [type,arr] of Object.entries(payload?.crossRows||{})) for(const r of (Array.isArray(arr)?arr:[])){const x=sanitizeLabRow(r,type);if(x)rows.push(x);}
  const evidence=sanitizeEvidence(payload?.evidence); return {id:'ls_'+now.toString(36)+'_'+Math.random().toString(36).slice(2,7),ts:now,source:'LIVE_PUBLIC_MARKET_DATA',activeTab:String(payload?.activeTab||''),rows:rows.slice(0,250),evidence,meta:{rowCount:rows.length,executable:rows.filter(x=>x.execState==='EXECUTABLE').length,capturedBooks:evidence?.capturedBooks||0,userTs:Number(payload?.ts||now)}};
}
function addLabSnapshot(payload){
  const snap=sanitizeLabSnapshot(payload); LAB.snapshots=[...LAB.snapshots,snap].slice(-600); LAB.metrics=deriveLabMetrics(LAB); labEvent('SNAPSHOT',{id:snap.id,rowCount:snap.meta.rowCount,executable:snap.meta.executable}); return snap;
}
function syntheticLabSeed(notional=1000){
  const n=Math.max(100,Number(notional)||1000);
  const mk=(id,sym,a,b,gross,net,slip=.02,fee=.10,depth=5000)=>({
    id,sym,type:'futures',full:`${sym} / Futures`,longVenue:a,shortVenue:b,
    aVenueId:a,bVenueId:b,aVenue:a,bVenue:b,aMarketSym:sym,bMarketSym:sym,
    aBid:100,aAsk:100.05,bBid:100.40,bAsk:100.45,
    execGross:gross,execNet:net,execSlip:slip,execFee:fee,execMaxN:Math.max(n,depth),
    execState:'EXECUTABLE',execReason:'SYNTHETIC_QA_FIXTURE',execEvidenceSource:'synthetic-fixture',
    quoteAgeMs:220,bookAgeMs:280,dataAgeMs:280,persistMs:8000,persistPct:92,
    volume:100000,score:90,ts:Date.now(),_source:'synthetic-fixture',snapshotId:'synthetic'
  });
  return [
    mk('qa_btc','BTCUSDT','binance','bybit',.62,.50,.025,.10,Math.max(n,9000)),
    mk('qa_eth','ETHUSDT','bybit','okx',.48,.37,.035,.10,Math.max(n,6500)),
    mk('qa_sol','SOLUSDT','okx','gate',.36,.25,.045,.10,Math.max(n,4000))
  ];
}
function runLabScenario(payload){
  const scenario=String(payload?.scenario||'baseline');
  const loops=Math.max(1,Math.min(5000,Number(payload?.loops)||250));
  const snaps=Array.isArray(payload?.snapshotIds)&&payload.snapshotIds.length?LAB.snapshots.filter(s=>payload.snapshotIds.includes(s.id)):LAB.snapshots.slice(-Math.min(250,LAB.snapshots.length));
  const params={latencyMs:Math.max(0,Number(payload?.latencyMs)||0),extraSlipPct:Math.max(0,Number(payload?.extraSlipPct)||0),partialFillPct:clampNum(Number(payload?.partialFillPct??100),0,100),legRejectPct:clampNum(Number(payload?.legRejectPct)||0,0,100),hedgePenaltyPct:Math.max(0,Number(payload?.hedgePenaltyPct)||0)};
  const candidates=extractLabCandidates(snaps,payload,{includeRejected:true});
  let seed=candidates.slice(-Math.min(candidates.length,2000));
  let sourceMode='LIVE_EVIDENCE';
  if(!seed.length){
    seed=syntheticLabSeed(Number(payload?.notionalPerLeg)||1000);
    sourceMode='SYNTHETIC_QA';
  }
  let executable=0,rejected=0,pnl=0,positive=0,slip=0,fees=0,notional=0,stale=0,partial=0,legReject=0;const reasons={};
  for(let i=0;i<loops;i++){
    const r=seed[i%seed.length];
    if(String(r.execState||'')!=='EXECUTABLE'){
      rejected++;
      const reason=String(r.execReason||'REPLAY_REJECT')||'REPLAY_REJECT';
      reasons[reason]=(reasons[reason]||0)+1;
      continue;
    }
    const base=Number(r.execNet||0);let net=base;
    if(scenario==='latency'||scenario==='combined') net-=params.latencyMs*0.0005;
    if(scenario==='slippage'||scenario==='combined') net-=params.extraSlipPct;
    if(scenario==='partial'||scenario==='combined') net*=params.partialFillPct/100;
    if(scenario==='leg-reject'||scenario==='combined') { if(((i*37)%100)<params.legRejectPct){rejected++;legReject++;reasons.LEG_REJECT=(reasons.LEG_REJECT||0)+1; if(params.hedgePenaltyPct){ const hn=Math.max(1,Number(payload?.notionalPerLeg)||1000); pnl-=hn*params.hedgePenaltyPct/100; } continue;} }
    if(scenario==='stale') { stale++;rejected++;reasons.STALE=(reasons.STALE||0)+1;continue; }
    if(scenario==='depth') { const cap=Number(r.execMaxN||0); const need=Math.max(1,(Number(payload?.notionalPerLeg)||1000)*6); if(cap<need){rejected++;reasons.INSUFFICIENT_DEPTH=(reasons.INSUFFICIENT_DEPTH||0)+1;continue;} }
    if(net<=0){rejected++;reasons.NET_NON_POSITIVE=(reasons.NET_NON_POSITIVE||0)+1;continue;}
    executable++;if(net>0)positive++;const n=Math.max(1,Number(payload?.notionalPerLeg||1000));const v=n*net/100;pnl+=v;notional+=n;slip+=Number(r.execSlip||0)+(scenario==='slippage'||scenario==='combined'?params.extraSlipPct:0);fees+=Number(r.execFee||0);
    if(scenario==='partial'||scenario==='combined')partial++;
  }
  const report={id:'lab_'+Date.now().toString(36)+'_'+Math.random().toString(36).slice(2,7),ts:Date.now(),scenario,loops,sourceSnapshots:snaps.length,sourceMode,params,stats:{samples:loops,executable,rejected,rejectRatePct:loops?rejected/loops*100:0,positiveTrades:positive,hitRatePct:loops?positive/loops*100:0,netPnlUsd:pnl,avgPnlUsd:loops?pnl/loops:0,avgExecNetPct:executable?pnl/(Math.max(1,notional))*100:0,avgSlipPct:loops?slip/loops:0,avgFeePct:loops?fees/loops:0,notionalUsd:notional,forcedStale:stale,partialTrades:partial,legRejects:legReject,reasons,capitalStressPct:params.partialFillPct<100||params.legRejectPct>0||params.latencyMs>0||params.extraSlipPct>0}};
  LAB.runs=[...LAB.runs,report].slice(-300);labEvent('RUN',{id:report.id,scenario,loops,sourceSnapshots:snaps.length,sourceMode});return report;
}
function clampNum(v,a,b){if(!isFinite(v))return a;return Math.max(a,Math.min(b,v));}

function engineFeePct(row,fees){
  const [kA,kB]=rowLegKinds({type:row.type});
  const fee=(id,kind)=>{const f=fees?.[id];const v=typeof f==='object'&&f?f[kind]:(kind==='futures'?f:undefined);return safeNum(v,FEE_TABLE[botVenueId(id)]?.[kind]?.taker??0.05);};
  return fee(row.aVenueId,kA)+fee(row.bVenueId,kB);
}
function engineQuotes(row){
  const aBid=safeNum(row.a?.bid??row.aBid),aAsk=safeNum(row.a?.ask??row.aAsk),bBid=safeNum(row.b?.bid??row.bBid),bAsk=safeNum(row.b?.ask??row.bAsk);
  const out=[];
  if(aAsk>0&&bBid>0&&bBid/aAsk<1.25)out.push({gross:(bBid/aAsk-1)*100,dir:`↑ ${row.a?.venue||row.aVenue||row.aVenueId} / ↓ ${row.b?.venue||row.bVenue||row.bVenueId}`,buyVenue:row.a?.venue||row.aVenue||row.aVenueId,sellVenue:row.b?.venue||row.bVenue||row.bVenueId});
  if(bAsk>0&&aBid>0&&aBid/bAsk<1.25)out.push({gross:(aBid/bAsk-1)*100,dir:`↑ ${row.b?.venue||row.bVenue||row.bVenueId} / ↓ ${row.a?.venue||row.aVenue||row.aVenueId}`,buyVenue:row.b?.venue||row.bVenue||row.bVenueId,sellVenue:row.a?.venue||row.aVenue||row.aVenueId});
  return out.sort((x,y)=>y.gross-x.gross)[0]||null;
}
const STRATEGY_PROFILES={
  safe:{name:'SAFE',maxGrossSanityPct:5,minNetPct:.20,minPersistenceMs:5000,minPersistencePct:70,minDepthUsd:1000,conservativeSlipPct:.12,latencyMs:150,maxAgeMs:1500},
  balanced:{name:'BALANCED',maxGrossSanityPct:7,minNetPct:.10,minPersistenceMs:3000,minPersistencePct:60,minDepthUsd:500,conservativeSlipPct:.10,latencyMs:150,maxAgeMs:2000},
  research:{name:'RESEARCH',maxGrossSanityPct:12,minNetPct:.05,minPersistenceMs:1500,minPersistencePct:50,minDepthUsd:100,conservativeSlipPct:.08,latencyMs:100,maxAgeMs:3000},
  stress:{name:'STRESS',maxGrossSanityPct:25,minNetPct:0,minPersistenceMs:0,minPersistencePct:0,minDepthUsd:0,conservativeSlipPct:.05,latencyMs:50,maxAgeMs:5000}
};
function resolveStrategyParams(payload){
  const requested=String(payload?.params?.profile||'balanced').toLowerCase();
  const base=STRATEGY_PROFILES[requested]||STRATEGY_PROFILES.balanced;
  const x=payload?.params||{};
  const pick=(key,def)=>x[key]===undefined?def:safeNum(x[key],def);
  return {
    profile:requested in STRATEGY_PROFILES?requested:'balanced',
    notional:Math.max(1,pick('notional',1000)),
    capital:Math.max(1,pick('capital',10000)),
    allocationPct:clampNum(pick('allocationPct',50),1,100),
    fastSlipPct:Math.max(0,pick('fastSlipPct',.03)),
    conservativeSlipPct:Math.max(0,pick('conservativeSlipPct',base.conservativeSlipPct)),
    latencyMs:Math.max(0,pick('latencyMs',base.latencyMs)),
    minNetPct:pick('minNetPct',base.minNetPct),
    minPersistenceMs:Math.max(0,pick('minPersistenceMs',base.minPersistenceMs)),
    minPersistencePct:clampNum(pick('minPersistencePct',base.minPersistencePct),0,100),
    minDepthUsd:Math.max(0,pick('minDepthUsd',base.minDepthUsd)),
    maxAgeMs:Math.max(0,pick('maxAgeMs',base.maxAgeMs)),
    maxGrossSanityPct:Math.max(.1,pick('maxGrossSanityPct',base.maxGrossSanityPct)),
    fees:x.fees||{}
  };
}
function evaluateStrategyRows(rows,p){
  const latencyHaircut=p.latencyMs*0.0002;
  const effectiveNotional=Math.min(p.notional,p.capital*(p.allocationPct/100)/2);
  const results=[];
  const counts={fast:0,depth:0,conservative:0,persistence:0,capacity:0,paperReady:0,watchExecution:0,watchPrice:0,anomaly:0};
  for(const r of rows){
    const q=engineQuotes(r); if(!q)continue;
    const fee=engineFeePct(r,p.fees);
    const gross=Number(q.gross);
    const quoteAge=safeNum(r.quoteAgeMs, safeNum(r.dataAgeMs,Infinity));
    const bookAge=safeNum(r.bookAgeMs,Infinity);
    const fastNet=gross-fee-p.fastSlipPct;
    const consNet=gross-fee-p.conservativeSlipPct-latencyHaircut;
    const sanityOk=gross<=p.maxGrossSanityPct;
    const ageOk=quoteAge<=p.maxAgeMs;
    const hasBookAge=r.bookAgeMs!==null&&r.bookAgeMs!==undefined&&Number.isFinite(Number(r.bookAgeMs));
    const executionAgeOk=ageOk && hasBookAge && bookAge<=p.maxAgeMs;
    const depthReady=String(r.execState||'')==='EXECUTABLE'&&hasBookAge&&safeNum(r.execMaxN,-1)>=p.minDepthUsd&&safeNum(r.execNet,-999)>=p.minNetPct&&executionAgeOk;
    const depthNet=depthReady?safeNum(r.execNet):null;
    const persistReady=(safeNum(r.persistMs)>=p.minPersistenceMs||safeNum(r.persistPct)>=p.minPersistencePct)&&ageOk;
    const persistNet=persistReady?fastNet:null;
    const cap=depthReady?Math.min(effectiveNotional,safeNum(r.execMaxN,0)):0;
    const capReady=depthReady&&cap>0&&cap>=Math.min(p.minDepthUsd,effectiveNotional);
    const capNet=capReady?fastNet:null;
    const priceReady=sanityOk&&ageOk&&fastNet>=p.minNetPct&&consNet>=p.minNetPct;
    const models={
      fast:{net:fastNet,ready:sanityOk&&ageOk&&fastNet>=p.minNetPct},
      depth:{net:depthNet,ready:depthReady},
      conservative:{net:consNet,ready:sanityOk&&ageOk&&consNet>=p.minNetPct},
      persistence:{net:persistNet,ready:persistReady&&persistNet!=null&&persistNet>=p.minNetPct},
      capacity:{net:capNet,ready:capReady,notional:cap}
    };
    Object.keys(models).forEach(k=>{if(models[k].ready)counts[k]++;});
    const independentGroups=(priceReady?1:0)+(depthReady?1:0)+(persistReady?1:0)+(capReady?1:0);
    let decision='IGNORE',reason='INSUFFICIENT_GATES';
    if(!sanityOk){decision='ANOMALY';reason=`PRICE_SANITY gross ${gross.toFixed(3)}% > ${p.maxGrossSanityPct.toFixed(3)}%`;counts.anomaly++;}
    else if(!ageOk){decision='STALE';reason=`QUOTE_AGE ${Math.round(quoteAge)}ms > ${p.maxAgeMs}ms`;}
    else if(priceReady&&depthReady&&persistReady&&capReady&&independentGroups>=3){decision='PAPER_READY';reason='ALL_STRICT_GATES';counts.paperReady++;}
    else if(priceReady&&persistReady&&capReady){decision='WATCH_EXECUTION';reason='PRICE+PERSISTENCE+CAPACITY; DEPTH NOT CONFIRMED';counts.watchExecution++;}
    else if(fastNet>=p.minNetPct){decision='WATCH_PRICE';reason='TOP_OF_BOOK ONLY';counts.watchPrice++;}
    results.push({id:r.id,sym:r.sym,type:r.type,longVenue:q.buyVenue,shortVenue:q.sellVenue,gross,fee,ageMs:Math.max(quoteAge,bookAge),quoteAgeMs:quoteAge,bookAgeMs:r.bookAgeMs==null?null:bookAge,independentGroups,decision,decisionReason:reason,sanityOk,models,execState:r.execState||'',execReason:r.execReason||'',observedDepth:safeNum(r.execMaxN,0),execNet:r.execNet==null?null:safeNum(r.execNet),profile:p.profile});
  }
  const avg=(key,readyOnly=false)=>{const a=results.filter(x=>{const m=x.models[key];return m&&m.net!=null&&(!readyOnly||m.ready)}).map(x=>Number(x.models[key].net));return a.length?a.reduce((s,v)=>s+v,0)/a.length:null;};
  const max=(key)=>{const a=results.map(x=>x.models[key]?.net).filter(v=>v!=null).map(Number);return a.length?Math.max(...a):null;};
  const models={
    fast:{positive:counts.fast,ready:counts.fast,avgNet:avg('fast'),maxNet:max('fast'),note:'Top-of-book gross − fees − fast slippage; never a fill guarantee.'},
    depth:{positive:results.filter(x=>x.models.depth.net!=null).length,ready:counts.depth,avgNet:avg('depth',true),maxNet:max('depth'),note:'Confirmed execution/depth gate.'},
    conservative:{positive:results.filter(x=>x.models.conservative.net!=null&&x.models.conservative.net>=p.minNetPct).length,ready:counts.conservative,avgNet:avg('conservative'),maxNet:max('conservative'),note:`Extra slip ${p.conservativeSlipPct.toFixed(3)}% + latency haircut ${latencyHaircut.toFixed(3)}%.`},
    persistence:{positive:counts.persistence,ready:counts.persistence,avgNet:avg('persistence',true),maxNet:max('persistence'),note:`Persistence ≥ ${p.minPersistenceMs}ms or ${p.minPersistencePct}%.`},
    capacity:{positive:counts.capacity,ready:counts.capacity,avgNet:avg('capacity',true),maxNet:max('capacity'),note:`Capacity is depth-backed only; cap $${effectiveNotional.toFixed(0)} / leg.`},
    consensus:{positive:counts.paperReady,ready:counts.paperReady,avgNet:results.filter(x=>x.decision==='PAPER_READY').length?results.filter(x=>x.decision==='PAPER_READY').reduce((s,x)=>s+x.models.fast.net,0)/results.filter(x=>x.decision==='PAPER_READY').length:null,maxNet:results.filter(x=>x.decision==='PAPER_READY').length?Math.max(...results.filter(x=>x.decision==='PAPER_READY').map(x=>x.models.fast.net)):null,note:'PAPER_READY requires strict price + quote freshness + book freshness + depth + persistence + capacity gates. No 2-model shortcut.'}
  };
  results.sort((a,b)=>{const rank=d=>({PAPER_READY:0,WATCH_EXECUTION:1,WATCH_PRICE:2,STALE:3,ANOMALY:4,IGNORE:5}[d]??9);return rank(a.decision)-rank(b.decision)||(b.models.fast.net||-999)-(a.models.fast.net||-999);});
  return {results,counts,effectiveNotional,models,latencyHaircut};
}
function runStrategyMatrix(payload){
  const rows=[]; for(const [type,arr] of Object.entries(payload?.rows||{})) for(const r of (Array.isArray(arr)?arr:[])) if(['spot','futures','futuresSpot'].includes(type)&&r)rows.push({...r,type});
  const p=resolveStrategyParams(payload);
  const ev=evaluateStrategyRows(rows,p);
  const profiles={};
  for(const [key,preset] of Object.entries(STRATEGY_PROFILES)){
    const pp=resolveStrategyParams({params:{...payload?.params,profile:key,...preset}});
    const e=evaluateStrategyRows(rows,pp);
    profiles[key]={name:preset.name,paperReady:e.counts.paperReady,watchExecution:e.counts.watchExecution,watchPrice:e.counts.watchPrice,anomaly:e.counts.anomaly,depthReady:e.counts.depth,avgPaperNet:e.models.consensus.avgNet,maxPaperNet:e.models.consensus.maxNet,effectiveNotional:e.effectiveNotional};
  }
  return {ok:true,version:ENGINE_VERSION,generatedAt:Date.now(),profile:p.profile,params:p,summary:{candidates:rows.length,fastPositive:ev.counts.fast,depthReady:ev.counts.depth,conservativePositive:ev.counts.conservative,persistencePositive:ev.counts.persistence,capacityReady:ev.counts.capacity,consensus:ev.counts.paperReady,paperReady:ev.counts.paperReady,watchExecution:ev.counts.watchExecution,watchPrice:ev.counts.watchPrice,anomaly:ev.counts.anomaly,effectiveNotional:ev.effectiveNotional},models:ev.models,profiles,opportunities:ev.results.slice(0,100)};
}



const BOT_VENUES=[
  ['binance','Binance','BINANCE_API_KEY','BINANCE_API_SECRET'],
  ['bybit','Bybit','BYBIT_API_KEY','BYBIT_API_SECRET'],
  ['okx','OKX','OKX_API_KEY','OKX_API_SECRET'],
  ['bitget','Bitget','BITGET_API_KEY','BITGET_API_SECRET'],
  ['gate','Gate','GATE_API_KEY','GATE_API_SECRET']
];
const BOT_ORDER_TYPES=['MARKET','LIMIT','IOC_LIMIT','FOK_LIMIT'];
// Базові комісії бірж (звичайний рівень, без VIP і знижок за токен), % на одну ногу.
// Перевірено за сторінками комісій бірж 26.12.2026. Ця сама таблиця — у HTML (FEE_TABLE);
// тест qa_fees_v61 вимагає, щоб вони збігались. Бот бере комісію лише звідси, а не з даних сторінки.
const FEE_TABLE=Object.freeze({
  binance:{spot:{maker:0.1,taker:0.1},futures:{maker:0.02,taker:0.05}},
  bybit:{spot:{maker:0.1,taker:0.1},futures:{maker:0.02,taker:0.055}},
  okx:{spot:{maker:0.08,taker:0.1},futures:{maker:0.02,taker:0.05}},
  bitget:{spot:{maker:0.1,taker:0.1},futures:{maker:0.02,taker:0.06}},
  gate:{spot:{maker:0.1,taker:0.1},futures:{maker:0.02,taker:0.05}}
});
const FEE_OVERRIDE_MAX_PCT=1;
const FEE_MISMATCH_TOLERANCE_PCT=0.0005;
function legKind(q,fallback){const k=String(q?.kind||'').toLowerCase();if(k==='spot')return 'spot';if(k==='fut'||k==='futures'||k==='swap'||k==='perp')return 'futures';return fallback;}
function rowLegKinds(r){const t=String(r?.type||'');const [fa,fb]=t==='spot'?['spot','spot']:t==='futuresSpot'?['futures','spot']:['futures','futures'];return [legKind(r?.a,fa),legKind(r?.b,fb)];}
function legFeePct(cfg,venue,kind){const id=botVenueId(venue),base=FEE_TABLE[id]?.[kind]?.taker;if(base==null)return null;const o=Number(cfg?.feeOverrides?.[id]?.[kind]);return Number.isFinite(o)&&o>=0&&o<=FEE_OVERRIDE_MAX_PCT?o:base;}
// Комісія угоди в один бік (дві ноги, тейкер). Повертає null, якщо біржа невідома.
function rowFeePct(cfg,r){const [ka,kb]=rowLegKinds(r);const a=legFeePct(cfg,r?.a?.venueId||r?.a?.venue||r?.aVenueId,ka),b=legFeePct(cfg,r?.b?.venueId||r?.b?.venue||r?.bVenueId,kb);return a==null||b==null?null:a+b;}
function normalizeFeeOverrides(v){const out={};if(!v||typeof v!=='object')return out;for(const [id] of BOT_VENUES){const src=v[id];if(!src||typeof src!=='object')continue;const o={};for(const k of ['spot','futures']){const n=Number(src[k]);if(Number.isFinite(n)&&n>=0&&n<=FEE_OVERRIDE_MAX_PCT)o[k]=n;}if(Object.keys(o).length)out[id]=o;}return out;}
const BOT_DEFAULT_CONFIG={
  mode:'paper',running:false,settingsMode:'standard',aggression:'balanced',notionalFactor:1,maxTotalNotionalFactor:1,maxChildOrderFactor:1,capitalUtilizationPct:85,capitalUsd:10000,maxTotalNotional:5000,notionalPerLeg:1000,maxChildOrderNotional:1000,leverage:1,
  candidateSource:'signals',whitelistEnabled:true,whitelist:[],allowedVenues:{binance:true,bybit:true,okx:true,bitget:true,gate:true},
  marketModes:{spotSpot:true,futuresFutures:true,futuresSpot:true},
  entryOrderA:'IOC_LIMIT',entryOrderB:'IOC_LIMIT',exitOrderA:'IOC_LIMIT',exitOrderB:'IOC_LIMIT',
  takeProfitNetPct:.05,stopLossNetPct:-.20,minExpectedPnlPct:.08,maxPerSymbol:1,staleExitMs:30000,maxConsecLosses:4,lossPauseMin:15,
  minDepthCoveragePct:150,maxLegDriftBps:8,maxRequotes:2,killOnDataLoss:true,maxResidualPct:2,
  minNetExec:.20,minEntryGross:.25,minPersistenceMs:5000,maxAgeMs:1500,maxSlippage:.20,minDepthUsd:1000,maxOpen:3,maxHoldMin:30,cooldownMs:15000,maxDailyLossUsd:100,maxGrossSanityPct:5,
  allowFunding:false,allowBasis:false,allowFuturesSpot:false,allowedTypes:{spot:true,futures:true,futuresSpot:true},
  treasuryMode:'equal',venueCapitalUsd:{binance:2000,bybit:2000,okx:2000,bitget:2000,gate:2000},
  orderLifecycle:'paper-sim',executionEvidenceRequired:true,feeOverrides:{}
};
function normalizeBotConfig(input={}){
  const x={...BOT_DEFAULT_CONFIG,...(input||{})};
  x.mode='paper'; x.running=false; x.settingsMode=['standard','advanced'].includes(x.settingsMode)?x.settingsMode:'standard'; x.aggression=['conservative','balanced','aggressive'].includes(x.aggression)?x.aggression:'balanced'; x.notionalFactor=clampNum(safeNum(x.notionalFactor,1),.1,3); x.maxTotalNotionalFactor=clampNum(safeNum(x.maxTotalNotionalFactor,1),.1,3); x.maxChildOrderFactor=clampNum(safeNum(x.maxChildOrderFactor,1),.1,3); x.capitalUtilizationPct=clampNum(safeNum(x.capitalUtilizationPct,85),10,100);
  x.capitalUsd=Math.max(0,safeNum(x.capitalUsd,10000)); x.maxTotalNotional=Math.max(0,safeNum(x.maxTotalNotional,5000));
  x.notionalPerLeg=Math.max(0,safeNum(x.notionalPerLeg,1000)); x.maxChildOrderNotional=Math.max(1,safeNum(x.maxChildOrderNotional,x.notionalPerLeg));
  x.leverage=clampNum(Math.round(safeNum(x.leverage,1)),1,50); x.maxOpen=Math.max(1,Math.round(safeNum(x.maxOpen,3))); x.maxHoldMin=Math.max(1,safeNum(x.maxHoldMin,30));
  x.maxAgeMs=Math.max(0,safeNum(x.maxAgeMs,1500)); x.minDepthUsd=Math.max(0,safeNum(x.minDepthUsd,1000)); x.minDepthCoveragePct=Math.max(100,safeNum(x.minDepthCoveragePct,150));
  x.maxSlippage=Math.max(0,safeNum(x.maxSlippage,.2)); x.maxLegDriftBps=Math.max(0,safeNum(x.maxLegDriftBps,8)); x.maxRequotes=Math.max(0,Math.round(safeNum(x.maxRequotes,2))); x.maxResidualPct=clampNum(safeNum(x.maxResidualPct,2),0,100);
  x.takeProfitNetPct=Math.max(.01,safeNum(x.takeProfitNetPct,.05)); x.stopLossNetPct=-Math.abs(safeNum(x.stopLossNetPct,-.2)||.2); x.minExpectedPnlPct=Math.max(0,safeNum(x.minExpectedPnlPct,.08)); x.maxPerSymbol=Math.max(1,Math.round(safeNum(x.maxPerSymbol,1))); x.staleExitMs=Math.max(1000,safeNum(x.staleExitMs,30000)); x.maxConsecLosses=Math.max(1,Math.round(safeNum(x.maxConsecLosses,4))); x.lossPauseMin=Math.max(0,safeNum(x.lossPauseMin,15));
  x.minNetExec=safeNum(x.minNetExec,.2); x.minEntryGross=safeNum(x.minEntryGross,.25); x.minPersistenceMs=Math.max(0,safeNum(x.minPersistenceMs,5000)); x.maxGrossSanityPct=Math.max(.1,safeNum(x.maxGrossSanityPct,5)); x.cooldownMs=Math.max(0,safeNum(x.cooldownMs,15000)); x.maxDailyLossUsd=Math.max(0,safeNum(x.maxDailyLossUsd,100));
  x.allowedVenues={...BOT_DEFAULT_CONFIG.allowedVenues,...(x.allowedVenues||{})}; BOT_VENUES.forEach(([id])=>x.allowedVenues[id]=x.allowedVenues[id]!==false);
  x.marketModes={...BOT_DEFAULT_CONFIG.marketModes,...(x.marketModes||{})};
  x.entryOrderA=BOT_ORDER_TYPES.includes(x.entryOrderA)?x.entryOrderA:'IOC_LIMIT'; x.entryOrderB=BOT_ORDER_TYPES.includes(x.entryOrderB)?x.entryOrderB:'IOC_LIMIT'; x.exitOrderA=BOT_ORDER_TYPES.includes(x.exitOrderA)?x.exitOrderA:'IOC_LIMIT'; x.exitOrderB=BOT_ORDER_TYPES.includes(x.exitOrderB)?x.exitOrderB:'IOC_LIMIT';
  x.candidateSource=['signals','whitelist','watchlist','signals+whitelist','signals+watchlist'].includes(x.candidateSource)?x.candidateSource:'signals';
  x.whitelistEnabled=x.whitelistEnabled!==false; x.whitelist=Array.isArray(x.whitelist)?x.whitelist.map(s=>String(s).toUpperCase().replace(/[^A-Z0-9]/g,'')).filter(Boolean).slice(0,100):[];
  x.killOnDataLoss=x.killOnDataLoss!==false; x.allowFunding=false; x.allowBasis=false;
  x.allowedTypes={spot:x.marketModes.spotSpot!==false,futures:x.marketModes.futuresFutures!==false,futuresSpot:x.marketModes.futuresSpot!==false};
  x.treasuryMode=['equal','manual'].includes(x.treasuryMode)?x.treasuryMode:'equal';
  x.venueCapitalUsd={...(BOT_DEFAULT_CONFIG.venueCapitalUsd||{}),...(x.venueCapitalUsd||{})};
  const enabledIds=BOT_VENUES.map(x=>x[0]);
  const sum=Math.max(0,enabledIds.reduce((n,id)=>n+Math.max(0,safeNum(x.venueCapitalUsd[id],0)),0));
  if(x.treasuryMode==='equal'||sum<=0){const on=enabledIds.filter(id=>x.allowedVenues?.[id]!==false);const each=on.length?x.capitalUsd/on.length:0;enabledIds.forEach(id=>x.venueCapitalUsd[id]=x.allowedVenues?.[id]===false?0:each);}else{const scale=x.capitalUsd/sum;enabledIds.forEach(id=>x.venueCapitalUsd[id]=Math.max(0,safeNum(x.venueCapitalUsd[id],0))*scale);}
  x.orderLifecycle='paper-sim';x.executionEvidenceRequired=true;
  x.feeOverrides=normalizeFeeOverrides(x.feeOverrides);
  return x;
}
const BOT_DEFAULT={version:3,mode:'paper',running:false,config:normalizeBotConfig(BOT_DEFAULT_CONFIG),positions:[],fills:[],orders:[],cooldowns:{},events:[],stats:{consecLosses:0},pausedUntil:0,updatedAt:Date.now()};
const BOT_STATE_FILE_V56=path.join(STATE_DIR,'bot_state_v57.json');
function loadBot(){
  for(const file of [BOT_STATE_FILE_V56,path.join(__dirname,'bot_state_v56.json'),path.join(__dirname,'bot_state_v55.json'),path.join(__dirname,'bot_state_v54_2.json'),path.join(__dirname,'bot_state_v54.json'),path.join(__dirname,'bot_state_v53.json'),path.join(__dirname,'bot_state_v52.json')]){
    try{if(!fs.existsSync(file))continue;const x=JSON.parse(fs.readFileSync(file,'utf8'));const cfg=normalizeBotConfig({...BOT_DEFAULT_CONFIG,...(x.config||{})});return {...BOT_DEFAULT,...x,version:3,mode:'paper',running:false,config:cfg,positions:Array.isArray(x.positions)?x.positions:[],fills:Array.isArray(x.fills)?x.fills:[],orders:Array.isArray(x.orders)?x.orders:[],cooldowns:x.cooldowns||{},events:Array.isArray(x.events)?x.events:[]};}catch(e){console.error('BOT_STATE_READ',file,e.message)}}
  return {...BOT_DEFAULT};
}
const RECOVERY_STATES=['DETECTED','VALIDATING','LEG_A_SUBMITTED','LEG_A_FILLED','LEG_B_SUBMITTED','HEDGED','OPEN','PARTIAL_FILL','HEDGE_REQUIRED','RECOVERING','FLATTENED','FAILED'];
function seededFrac(i,k=0){const x=Math.sin((i+1)*12.9898+(k+1)*78.233)*43758.5453123;return x-Math.floor(x);}
function runRecoveryStress(payload={}){
  const loops=Math.max(1,Math.min(100000,Number(payload.loops)||10000)); const partialPct=clampNum(Number(payload.partialFillPct??10),0,100),rejectPct=clampNum(Number(payload.legRejectPct??5),0,100),hedgeFailPct=clampNum(Number(payload.hedgeFailPct??5),0,100),flattenFailPct=clampNum(Number(payload.flattenFailPct??5),0,100),flattenSlippagePct=Math.max(0,Number(payload.flattenSlippagePct)||0.15),notional=Math.max(1,Number(payload.notionalPerLeg)||1000);
  const stats={attempts:loops,open:0,hedged:0,partial:0,legARejects:0,legBRejects:0,hedgeRequired:0,hedgeFailures:0,flattenAttempts:0,flattened:0,recoveryFailures:0,aborted:0,maxUnhedgedNotional:0,residualNotional:0,recoveryPnlUsd:0,states:{},invariantViolations:[]}; const bump=s=>stats.states[s]=(stats.states[s]||0)+1;
  for(let i=0;i<loops;i++){let a=0,b=0;let state='DETECTED';bump(state);state='VALIDATING';bump(state);state='LEG_A_SUBMITTED';bump(state);if(seededFrac(i,2)*100<rejectPct){stats.legARejects++;stats.aborted++;state='ABORTED';bump(state);continue;}const aPartial=seededFrac(i,3)*100<partialPct;a=aPartial?notional*(seededFrac(i,4)*.6+.2):notional;state='LEG_A_FILLED';bump(state);if(aPartial){stats.partial++;state='PARTIAL_FILL';bump(state);}stats.maxUnhedgedNotional=Math.max(stats.maxUnhedgedNotional,Math.abs(a));state='LEG_B_SUBMITTED';bump(state);const bReject=seededFrac(i,5)*100<rejectPct;if(!bReject){const bPartial=seededFrac(i,6)*100<partialPct;b=bPartial?notional*(seededFrac(i,7)*.6+.2):notional;if(bPartial){stats.partial++;state='PARTIAL_FILL';bump(state);}}else stats.legBRejects++;if(bReject||Math.abs(a-b)>notional*.01){stats.hedgeRequired++;state='HEDGE_REQUIRED';bump(state);stats.maxUnhedgedNotional=Math.max(stats.maxUnhedgedNotional,Math.abs(a-b));state='RECOVERING';bump(state);const hedgeFail=seededFrac(i,8)*100<hedgeFailPct;if(!hedgeFail){stats.hedged++;state='HEDGED';bump(state);state='OPEN';bump(state);stats.open++;continue;}stats.hedgeFailures++;stats.flattenAttempts++;const flattenFail=seededFrac(i,9)*100<flattenFailPct;if(!flattenFail){stats.flattened++;stats.recoveryPnlUsd-=Math.abs(a-b)*flattenSlippagePct/100;state='FLATTENED';bump(state);continue;}stats.recoveryFailures++;stats.residualNotional+=Math.abs(a-b);state='FAILED';bump(state);continue;}stats.hedged++;stats.open++;state='HEDGED';bump(state);state='OPEN';bump(state);}
  stats.terminalCount=stats.open+stats.flattened+stats.recoveryFailures+stats.aborted; stats.recoverySuccessRatePct=stats.hedgeRequired?(stats.hedgeRequired-stats.recoveryFailures)/stats.hedgeRequired*100:100; stats.failedRecoveryRatePct=stats.hedgeRequired?stats.recoveryFailures/stats.hedgeRequired*100:0; stats.flattenRatePct=stats.hedgeRequired?stats.flattened/stats.hedgeRequired*100:0; if(stats.terminalCount!==loops)stats.invariantViolations.push(`terminal_count ${stats.terminalCount} != ${loops}`); if(stats.residualNotional<0)stats.invariantViolations.push('negative residual'); return {ok:stats.invariantViolations.length===0,params:{loops,partialPct,rejectPct,hedgeFailPct,flattenFailPct,flattenSlippagePct,notional},stats};
}
let BOT=loadBot();
function saveBot(){BOT.updatedAt=Date.now();debouncedWrite(BOT_STATE_FILE_V56,()=>JSON.stringify(BOT),500);}
function botSnapshot(){BOT.config=normalizeBotConfig(BOT.config||{});return JSON.parse(JSON.stringify(BOT));}
function botEvent(type,data={}){BOT.events=[...BOT.events,{...data,ts:Date.now(),type}].slice(-300);saveBot();}
function botConnections(){return {ok:true,withdrawalsAllowed:false,liveExecutionEnabled:false,venues:BOT_VENUES.map(([id,name,key,secret])=>({id,name,keyConfigured:Boolean(process.env[key]),secretConfigured:Boolean(process.env[secret]),permissions:{read:Boolean(process.env[key]&&process.env[secret]),trade:false,withdraw:false,transfer:false},enabled:BOT.config?.allowedVenues?.[id]!==false}))};}

function botTreasury(){
  const cfg=normalizeBotConfig(BOT.config||{}); const total=Math.max(0,safeNum(cfg.capitalUsd,0)); const venues={};
  for(const [id,name] of BOT_VENUES){const alloc=Math.max(0,safeNum(cfg.venueCapitalUsd?.[id],0));const openFor=BOT.positions.filter(x=>x.status==='OPEN'&&(botVenueId(x.longVenue)===id||botVenueId(x.shortVenue)===id));const reserved=openFor.reduce((n,x)=>n+safeNum(x.capitalUsed,0)/2,0);venues[id]={id,name,allocatedUsd:alloc,reservedUsd:reserved,freeUsd:Math.max(0,alloc-reserved)};}
  const allocated=Object.values(venues).reduce((n,v)=>n+v.allocatedUsd,0),reserved=Object.values(venues).reduce((n,v)=>n+v.reservedUsd,0);
  return {ok:allocated<=total+1e-8 && reserved<=allocated+1e-8,totalCapitalUsd:total,allocatedUsd:allocated,reservedUsd:reserved,freeUsd:Math.max(0,allocated-reserved),mode:cfg.treasuryMode,venues};
}
function botOrderLedger(){
  const orders=Array.isArray(BOT.orders)?BOT.orders:[]; const counts={orders:orders.length,filled:0,partial:0,rejected:0,canceled:0,residualUsd:0};
  for(const o of orders){if(o.status==='FILLED'||o.status==='SHADOW_FILLED')counts.filled++;if(o.status==='PARTIAL')counts.partial++;if(o.status==='REJECTED')counts.rejected++;if(o.status==='CANCELED')counts.canceled++;counts.residualUsd+=safeNum(o.residualNotional,0);}
  return {...counts,events:(BOT.events||[]).length,recent:orders.slice(-50).reverse()};
}
function botExecutionQuality(){
  const orders=(BOT.orders||[]); if(!orders.length)return {predictedSlipPct:null,actualSlipPct:null,fillRatioPct:null,samples:0};
  let ps=0,as=0,fc=0,req=0,n=0; for(const o of orders){ps+=safeNum(o.predictedSlipPct,0);as+=safeNum(o.actualSlipPct,o.predictedSlipPct);fc+=safeNum(o.filledQty,0);req+=Math.max(0,safeNum(o.requestedQty,0));n++;}
  return {predictedSlipPct:n?ps/n:null,actualSlipPct:n?as/n:null,fillRatioPct:req?fc/req*100:null,samples:n};
}
function botClockState(){
  const now=Date.now(), venues={}; let latest=null;
  for(const [id,name] of BOT_VENUES){let ts=0; for(const s of LAB.snapshots||[]){for(const r of s.rows||[]){if(r.aVenueId===id)ts=Math.max(ts,Number(r.aTs||0));if(r.bVenueId===id)ts=Math.max(ts,Number(r.bTs||0));}} venues[id]={name,ageMs:ts?Math.max(0,now-ts):null}; if(ts)latest=latest==null?ts:Math.max(latest,ts);}
  return {now,latestTs:latest,latestAgeMs:latest?Math.max(0,now-latest):null,venues,mode:'observed-data-age'};
}
function globalSystemHealth(){
  const html=fs.existsSync(HTML)?fs.readFileSync(HTML,'utf8'):''; const b=botConnections(); const tre=botTreasury(); const ord=botOrderLedger(); const qual=botExecutionQuality(); const clock=botClockState();
  return {ok:Boolean(HTML)&&tre.ok&&b.liveExecutionEnabled===false,version:ENGINE_VERSION,system:{ok:Boolean(HTML&&fs.existsSync(path.join(__dirname,'server.mjs')))},frontend:{ok:/function\s+ProfileView/.test(html)&&/function\s+BotLab/.test(html)&&/function\s+SystemHealth/.test(html)},execution:{ok:typeof planExecution==='function'&&typeof simulateOrderLifecycle==='function'&&typeof reconcileTwoLegs==='function'},paper:{ok:BOT.mode==='paper'&&b.liveExecutionEnabled===false},treasury:tre,orderLedger:{ok:ord.residualUsd>=0,...ord},security:{ok:b.withdrawalsAllowed===false&&b.liveExecutionEnabled===false,withdrawalsAllowed:b.withdrawalsAllowed,transfersAllowed:false,liveExecutionEnabled:b.liveExecutionEnabled},adapters:adapterHealth({labMetrics:LAB.metrics,botConnections:b}),journal:{events:(BOT.events||[]).length,orders:ord.orders},executionQuality:qual,clock};
}
function safeNum(v,d=0){if(v===null||v===undefined||v==='')return d;const n=Number(v);return isFinite(n)?n:d;}
function botVenueId(v){const s=String(v||'').toLowerCase();if(['binance','bybit','okx','bitget','gate'].includes(s))return s;return BOT_VENUES.find(([id,name])=>name.toLowerCase()===s)?.[0]||s;}
function botTypeAllowed(cfg,type){return ({spot:cfg.marketModes.spotSpot!==false,futures:cfg.marketModes.futuresFutures!==false,futuresSpot:cfg.marketModes.futuresSpot!==false}[type]??false);}
function botVenuesAllowed(cfg,a,b){return cfg.allowedVenues?.[botVenueId(a)]!==false&&cfg.allowedVenues?.[botVenueId(b)]!==false;}
function botSourceAllowed(cfg,req){const src=cfg.candidateSource||'signals';const sym=String(req.sym||'').toUpperCase().replace(/[^A-Z0-9]/g,'');const wl=new Set((cfg.whitelist||[]).map(x=>String(x).toUpperCase()));const signal=req.signalConfirmed!==false,white=req.whitelistMatch===true&&(!cfg.whitelistEnabled||wl.has(sym)),watch=req.watchlistMatch===true;if(src==='signals')return signal;if(src==='whitelist')return white;if(src==='watchlist')return watch;if(src==='signals+whitelist')return signal&&white;if(src==='signals+watchlist')return signal&&watch;return true;}
function requiredBotCapital(type,n,leverage){const N=Math.max(0,Number(n)||0),L=Math.max(1,Number(leverage)||1);if(type==='spot')return N*2*1.1;if(type==='futures')return (N/L)*2*1.1;return (N+N/L)*1.1;}
function genericPlannerFixture(input={}){const rule=(r,venue)=>({venue,symbol:String(input.symbol||'BTCUSDT'),qtyStep:safeNum(r?.qtyStep,.001),minQty:safeNum(r?.minQty,.001),minNotional:safeNum(r?.minNotional,5),maxOrderQty:r?.maxOrderQty==null?1000:safeNum(r.maxOrderQty,1000),maxOrders:r?.maxOrders==null?10:safeNum(r.maxOrders,10),priceTick:safeNum(r?.priceTick,.01),maxMarketNotional:r?.maxMarketNotional==null?Infinity:safeNum(r.maxMarketNotional,Infinity),wholeCoin:Boolean(r?.wholeCoin)});return planExecution({targetNotional:safeNum(input.targetNotional,1000),maxSlippagePct:safeNum(input.maxSlippagePct,.2),driftBpsPerSlice:safeNum(input.driftBpsPerSlice,0),buySide:String(input.buySide||'A'),ruleA:rule(input.ruleA,'A'),ruleB:rule(input.ruleB,'B'),books:input.books||{a:{asks:[[100,10],[100.1,10]],bids:[[99.9,10]]},b:{asks:[[100.5,10]],bids:[[100.4,10],[100.3,10]]}}});}
/* ═══ v60 BOT ENGINE — one source of truth for entries, exits, sizing, risk (server side, testable) ═══ */
function botEffective(cfg){
  return {perLeg:cfg.notionalPerLeg*cfg.notionalFactor,maxTotal:cfg.maxTotalNotional*cfg.maxTotalNotionalFactor,child:Math.max(1,cfg.maxChildOrderNotional*cfg.maxChildOrderFactor),capital:cfg.capitalUsd*cfg.capitalUtilizationPct/100};
}
// Expected result if the spread converges to zero mid-to-mid: entry gross − round-trip fees − cost of crossing both books on exit.
function expectedPnlPct({entryGross,feePct,exitCostPct}){return safeNum(entryGross)-2*safeNum(feePct)-safeNum(exitCostPct);}
function rowExitCostPct(r){
  const half=(q)=>{const b=safeNum(q?.bid,0),a=safeNum(q?.ask,0);return b>0&&a>=b?(a-b)/((a+b)/2)*100:0;};
  return (half(r.a)+half(r.b))/2+safeNum(r.execSlip,0);
}
// Mark an open position on the REVERSE side of the book: sell the long leg at its bid, buy back the short leg at its ask.
function markExitGross(p,r){
  if(!r)return null;
  const qs=[r.a,r.b].filter(Boolean);
  const L=qs.find(q=>botVenueId(q.venueId||q.venue)===botVenueId(p.longVenue)),S=qs.find(q=>botVenueId(q.venueId||q.venue)===botVenueId(p.shortVenue));
  const lb=safeNum(L?.bid,0),sa=safeNum(S?.ask,0);
  if(!(lb>0&&sa>0))return null;
  return (sa/lb-1)*100+safeNum(p.slippage,0); // + expected exit slippage (mirror of entry)
}
function rowLegs(r){const qs=[r?.a,r?.b].filter(Boolean),f=(v)=>qs.find(q=>botVenueId(q.venueId||q.venue)===botVenueId(v));return {L:f(r?.longVenue),S:f(r?.shortVenue)};}
function rowQuotesValid(r){const {L,S}=rowLegs(r);const ok=q=>safeNum(q?.bid,0)>0&&safeNum(q?.ask,0)>=safeNum(q?.bid,0);return Boolean(L&&S&&L!==S&&ok(L)&&ok(S));}
function positionPnlPct(p,exitGross,exitFeePct){return safeNum(p.entryGross)-safeNum(exitGross)-(safeNum(p.feePct)+safeNum(exitFeePct,p.feePct));}
function botExitDecision(req,cfg){
  if(req?.rowExists===false)return 'OPPORTUNITY_GONE';
  if(req?.feedHealthy===false&&cfg.killOnDataLoss)return 'DATA_LOSS';
  const pnl=req?.pnlNowPct==null?null:safeNum(req.pnlNowPct,null),age=safeNum(req?.ageMs,Infinity),hold=safeNum(req?.holdMin,0);
  if(age>cfg.staleExitMs)return 'STALE';
  const floor=req?.slFloorPct!=null?safeNum(req.slFloorPct,cfg.stopLossNetPct):cfg.stopLossNetPct; // SL is measured beyond the unavoidable cost of closing right now
  if(pnl!=null&&pnl<=floor)return 'STOP_LOSS';
  if(pnl!=null&&pnl>=cfg.takeProfitNetPct)return 'TAKE_PROFIT';
  if(hold>=cfg.maxHoldMin)return 'MAX_HOLD';
  return 'HOLD';
}
function paperDailyLoss(){const d=new Date(Date.now()).toDateString();const net=BOT.positions.filter(x=>x.status==='CLOSED'&&new Date(x.closedAt||0).toDateString()===d).reduce((n,x)=>n+safeNum(x.realizedPnl),0);return Math.max(0,-net);}
const botReject=(code,detail,status=409)=>{throw Object.assign(new Error(code),{status,code,detail});};
function paperOpen(req){
  if(BOT.mode!=='paper'||!BOT.running)botReject('BOT_NOT_RUNNING',undefined,409);
  // (start route resets tickDiag; see control routes below)
  const cfg=normalizeBotConfig(BOT.config||{});BOT.config=cfg;const eff=botEffective(cfg),now=Date.now();
  const n=Math.max(0,safeNum(req.notional)); if(!req.opId||!req.sym||n<=0)botReject('INVALID_PAPER_ORDER',undefined,400);
  const ev={state:String(req.execState||''),net:safeNum(req.entryNet,-999),gross:safeNum(req.entryGross,-999),quoteAge:safeNum(req.quoteAgeMs,Infinity),bookAge:safeNum(req.bookAgeMs,Infinity),slip:safeNum(req.slippage,Infinity),depth:safeNum(req.execMaxN,0),persist:safeNum(req.persistMs,0)};
  if(ev.state!=='EXECUTABLE'||ev.net<cfg.minNetExec||ev.gross<cfg.minEntryGross||ev.gross>cfg.maxGrossSanityPct||ev.quoteAge>cfg.maxAgeMs||ev.bookAge>cfg.maxAgeMs||ev.slip>cfg.maxSlippage||ev.depth<cfg.minDepthUsd||ev.persist<cfg.minPersistenceMs)botReject('PAPER_GATE_REJECTED',ev);
  const feePct=safeNum(req.feePct),exitCostPct=safeNum(req.exitCostPct,ev.slip);
  const expPnl=expectedPnlPct({entryGross:ev.gross,feePct,exitCostPct}),needPnl=Math.max(cfg.minExpectedPnlPct,cfg.takeProfitNetPct);
  if(!(expPnl>=needPnl))botReject('EXPECTED_PNL_TOO_LOW',{expectedPnlPct:expPnl,required:needPnl,entryGross:ev.gross,roundTripFeePct:2*feePct,exitCostPct});
  if(!botTypeAllowed(cfg,String(req.type||'')))botReject('MARKET_MODE_DISABLED');
  if(!botVenuesAllowed(cfg,req.longVenue,req.shortVenue))botReject('VENUE_DISABLED');
  if(botVenueId(req.longVenue)===botVenueId(req.shortVenue)&&String(req.type)!=='futuresSpot')botReject('SAME_VENUE_LEGS');
  if(cfg.killOnDataLoss&&req.feedHealthy!==true)botReject('DATA_LOSS_KILL_SWITCH');
  if(!botSourceAllowed(cfg,req))botReject('CANDIDATE_SOURCE_BLOCKED');
  if((BOT.pausedUntil||0)>now)botReject('LOSS_STREAK_PAUSE',{pausedUntil:BOT.pausedUntil});
  if(ev.depth<n*cfg.minDepthCoveragePct/100)botReject('DEPTH_COVERAGE_REJECTED',{requiredDepth:n*cfg.minDepthCoveragePct/100,observedDepth:ev.depth});
  if(safeNum(req.legDriftBps,0)>cfg.maxLegDriftBps)botReject('LEG_DRIFT_REJECTED');
  if(safeNum(req.requotes,0)>cfg.maxRequotes)botReject('MAX_REQUOTES_EXCEEDED');
  const entryA=BOT_ORDER_TYPES.includes(req.entryOrderA)?req.entryOrderA:cfg.entryOrderA,entryB=BOT_ORDER_TYPES.includes(req.entryOrderB)?req.entryOrderB:cfg.entryOrderB;
  const exitA=BOT_ORDER_TYPES.includes(req.exitOrderA)?req.exitOrderA:cfg.exitOrderA,exitB=BOT_ORDER_TYPES.includes(req.exitOrderB)?req.exitOrderB:cfg.exitOrderB;
  const plan=req.executionPlan||null;
  if(plan){if(!['READY','REDUCED'].includes(String(plan.status||''))||safeNum(plan.executableQty,0)<=0)botReject('EXECUTION_PLAN_REJECTED');const cap=Math.min(safeNum(plan.executableNotionalBuy,0),safeNum(plan.executableNotionalSell,0));if(cap<=0||n>cap+1e-8)botReject('EXECUTION_NOTIONAL_EXCEEDS_PLAN',{requested:n,plannedCap:cap});}
  const slices=Math.max(1,Math.ceil(n/eff.child)); if((entryA==='FOK_LIMIT'||entryB==='FOK_LIMIT')&&slices!==1)botReject('FOK_REQUIRES_SINGLE_SLICE',{slices});
  if(n>eff.perLeg+1e-8)botReject('NOTIONAL_PER_LEG_EXCEEDED',{n,limit:eff.perLeg});
  const open=BOT.positions.filter(x=>x.status==='OPEN'),totalOpen=open.reduce((a,x)=>a+safeNum(x.notional),0);
  if(eff.maxTotal>0&&totalOpen+n>eff.maxTotal+1e-8)botReject('MAX_TOTAL_NOTIONAL',{currentNotional:totalOpen,requestedNotional:n,maxTotalNotional:eff.maxTotal});
  if(open.length>=cfg.maxOpen)botReject('MAX_OPEN_REACHED');
  if(open.some(x=>x.opId===req.opId))botReject('ALREADY_OPEN');
  if(open.filter(x=>String(x.sym)===String(req.sym)).length>=cfg.maxPerSymbol)botReject('MAX_PER_SYMBOL');
  const last=safeNum(BOT.cooldowns[req.opId],0);if(cfg.cooldownMs>0&&last>0&&now-last<cfg.cooldownMs)botReject('COOLDOWN_ACTIVE');
  if(cfg.maxDailyLossUsd>0&&paperDailyLoss()>=cfg.maxDailyLossUsd)botReject('DAILY_LOSS_GUARD');
  const capitalUsed=Math.max(0,safeNum(req.capitalUsed,requiredBotCapital(req.type,n,cfg.leverage))),capitalOpen=open.reduce((a,x)=>a+safeNum(x.capitalUsed,requiredBotCapital(x.type,x.notional,cfg.leverage)),0);
  if(capitalOpen+capitalUsed>eff.capital+1e-8)botReject('CAPITAL_BUDGET_EXCEEDED',{capitalBudget:eff.capital,used:capitalOpen,requested:capitalUsed});
  const px=safeNum(req.entryPrice,0),qty=px>0?n/px:0;
  const p={id:'pb_'+now.toString(36)+'_'+Math.random().toString(36).slice(2,7),opId:req.opId,sym:req.sym,type:req.type||'futures',notional:n,qty,capitalUsed,leverage:cfg.leverage,entryGross:ev.gross,entryNet:ev.net,feePct,exitCostPct,expectedPnlPct:expPnl,slippage:ev.slip,direction:req.direction||'',longVenue:req.longVenue||'',shortVenue:req.shortVenue||'',dataAgeMs:safeNum(req.dataAgeMs),quoteAgeMs:ev.quoteAge,bookAgeMs:ev.bookAge,openedAt:now,status:'OPEN',reason:req.reason||'ALL_GATES_PASSED',entryOrderA:entryA,entryOrderB:entryB,exitOrderA:exitA,exitOrderB:exitB,candidateSource:cfg.candidateSource,whitelistMatch:Boolean(req.whitelistMatch),watchlistMatch:Boolean(req.watchlistMatch),executionPlan:plan?{status:plan.status,action:plan.action,plannedQty:safeNum(plan.executableQty),plannedCap:Math.min(safeNum(plan.executableNotionalBuy,0),safeNum(plan.executableNotionalSell,0)),slices:Number(plan.actual?.slices||slices)}:null,maxResidualPct:cfg.maxResidualPct};
  const mk=(leg,venue,orderType)=>({id:'ord_'+now.toString(36)+'_'+Math.random().toString(36).slice(2,7)+'_'+leg.toLowerCase(),positionId:p.id,opId:req.opId,leg,venue,marketType:p.type,symbol:p.sym,type:orderType,status:'SHADOW_FILLED',requestedQty:qty,filledQty:qty,residualQty:0,predictedSlipPct:ev.slip,actualSlipPct:ev.slip,createdAt:now,ackAt:now+1,filledAt:now+2,residualNotional:0,source:'paper-sim'});
  const oA=mk('A',p.longVenue,entryA),oB=mk('B',p.shortVenue,entryB);
  BOT.orders=[...(BOT.orders||[]),oA,oB].slice(-1000);p.orderIds=[oA.id,oB.id];
  BOT.positions=[...BOT.positions,p];BOT.cooldowns[req.opId]=now;
  for(const k of Object.keys(BOT.cooldowns))if(now-BOT.cooldowns[k]>3600000)delete BOT.cooldowns[k];
  botEvent('ORDER_LEDGER_FILLED',{positionId:p.id,orderIds:p.orderIds});botEvent('PAPER_OPEN',p);return botSnapshot();
}
function paperClose(req){
  const idx=BOT.positions.findIndex(x=>x.id===req.positionId&&x.status==='OPEN');if(idx<0)botReject('POSITION_NOT_FOUND',undefined,404);
  const cfg=normalizeBotConfig(BOT.config||{}),p=BOT.positions[idx],now=Date.now();
  const hasExit=req.exitGross!==null&&req.exitGross!==undefined&&req.exitGross!==''&&Number.isFinite(Number(req.exitGross));
  const exitGross=hasExit?Number(req.exitGross):safeNum(p.entryGross)+safeNum(p.exitCostPct); // unvalued exit: assume zero convergence AND pay the exit cost
  const feeOpen=safeNum(p.feePct),feeExit=safeNum(req.exitFeePct,feeOpen);
  const grossPnl=p.notional*(safeNum(p.entryGross)-exitGross)/100,feeUsd=p.notional*(feeOpen+feeExit)/100,realized=grossPnl-feeUsd;
  const closed={...p,status:'CLOSED',closedAt:now,exitGross,exitNet:req.exitNet==null?null:safeNum(req.exitNet),exitReason:req.reason||'MANUAL',exitValuation:hasExit?'MARKED':'UNVALUED_CONSERVATIVE',realizedPnl:realized,realizedPnlPct:p.notional>0?realized/p.notional*100:0,feesUsd:feeUsd,holdMs:now-p.openedAt};
  const mk=(leg,venue,orderType)=>({id:'ord_'+now.toString(36)+'_'+Math.random().toString(36).slice(2,7)+'_'+leg.toLowerCase(),positionId:p.id,opId:p.opId,leg,venue,marketType:p.type,symbol:p.sym,type:orderType,status:'SHADOW_FILLED',requestedQty:safeNum(p.qty,0),filledQty:safeNum(p.qty,0),residualQty:0,predictedSlipPct:safeNum(req.exitSlipPct,p.slippage),actualSlipPct:safeNum(req.exitSlipPct,p.slippage),createdAt:now,ackAt:now+1,filledAt:now+2,residualNotional:0,source:'paper-sim'});
  const eA=mk('A',p.longVenue,p.exitOrderA||'IOC_LIMIT'),eB=mk('B',p.shortVenue,p.exitOrderB||'IOC_LIMIT');
  BOT.orders=[...(BOT.orders||[]),eA,eB].slice(-1000);closed.exitOrderIds=[eA.id,eB.id];
  BOT.positions=[...BOT.positions.slice(0,idx),closed,...BOT.positions.slice(idx+1)];BOT.cooldowns[p.opId]=now;
  BOT.fills=[...BOT.fills,{positionId:p.id,openedAt:p.openedAt,closedAt:now,notional:p.notional,realizedPnl:realized,sym:p.sym}].slice(-500);
  BOT.stats=BOT.stats||{consecLosses:0};BOT.stats.consecLosses=realized<0?(BOT.stats.consecLosses||0)+1:0;
  if(BOT.stats.consecLosses>=cfg.maxConsecLosses&&cfg.lossPauseMin>0){BOT.pausedUntil=now+cfg.lossPauseMin*60000;BOT.stats.consecLosses=0;botEvent('LOSS_STREAK_PAUSE',{pausedUntil:BOT.pausedUntil});}
  botEvent('ORDER_LEDGER_EXIT',{positionId:p.id,orderIds:closed.exitOrderIds});botEvent('PAPER_CLOSE',{id:p.id,sym:p.sym,realizedPnl:realized,reason:closed.exitReason});return botSnapshot();
}
function botSizeEntry(r,cfg,ctx){
  const eff=botEffective(cfg),rawCap=Math.max(0,safeNum(r.execMaxN,0)),isFok=cfg.entryOrderA==='FOK_LIMIT'||cfg.entryOrderB==='FOK_LIMIT';
  const maxByCapital=(type,n,avail)=>{let lo=0,hi=Math.max(0,n);for(let i=0;i<30;i++){const m=(lo+hi)/2;if(requiredBotCapital(type,m,cfg.leverage)<=Math.max(0,avail)+1e-8)lo=m;else hi=m;}return lo;};
  const target=Math.min(eff.perLeg,rawCap*(100/Math.max(100,cfg.minDepthCoveragePct)),ctx.notionalLeft,isFok?eff.child:Infinity);
  let n=Math.min(target,maxByCapital(r.type,target,ctx.capitalLeft));
  const slices=Math.max(1,Math.ceil(n/eff.child)),driftPct=Math.max(0,slices-1)*cfg.maxLegDriftBps/100;
  if(!(n>0)||(isFok&&slices!==1)||safeNum(r.execSlip,0)+driftPct>cfg.maxSlippage)return null;
  return {n:Math.floor(n*100)/100,slices,driftPct};
}
function botTick(req={}){
  const cfg=normalizeBotConfig(BOT.config||{});BOT.config=cfg;const now=Date.now();
  const out={ok:true,running:Boolean(BOT.running),ts:now,closed:[],opened:[],skipped:{},errors:[]};
  if(!BOT.running||BOT.mode!=='paper'){BOT.tickDiag=null;return out;}
  const feedHealthy=req.feedHealthy!==false&&Array.isArray(req.rows);
  const rows=new Map();for(const r of (Array.isArray(req.rows)?req.rows:[]))if(r&&r.id)rows.set(String(r.id),r);
  const skip=(k)=>{out.skipped[k]=(out.skipped[k]||0)+1;};
  const execRowsSeen=[...rows.values()].filter(r=>r.execState==='EXECUTABLE');
  const nearMiss=execRowsSeen.filter(r=>safeNum(r.execNet,-999)>0).sort((a,b)=>safeNum(b.execNet)-safeNum(a.execNet)).slice(0,3)
    .map(r=>({sym:r.sym,execNet:+safeNum(r.execNet).toFixed(4),execGross:+safeNum(r.execGross).toFixed(4),persistMs:Math.round(safeNum(r.persistMs)),quoteAgeMs:Math.round(safeNum(r.quoteAgeMs)),execMaxN:Math.round(safeNum(r.execMaxN))}));
  // 1) manage open positions first
  for(const p of BOT.positions.filter(x=>x.status==='OPEN')){
    try{
      const r=rows.get(String(p.opId)),exitGross=markExitGross(p,r);
      const ageMs=r?Math.max(safeNum(r.quoteAgeMs,safeNum(r.dataAgeMs,Infinity)),safeNum(r.bookAgeMs,0)):Infinity;
      const pnlNowPct=exitGross==null?null:positionPnlPct(p,exitGross,p.feePct);
      const slFloorPct=-(2*safeNum(p.feePct)+safeNum(p.exitCostPct))+cfg.stopLossNetPct;
      const reason=botExitDecision({rowExists:Boolean(r),feedHealthy,pnlNowPct,slFloorPct,ageMs,holdMin:(now-p.openedAt)/60000},cfg);
      if(reason==='HOLD')continue;
      const valued=!['OPPORTUNITY_GONE','DATA_LOSS','STALE'].includes(reason)&&exitGross!=null;
      paperClose({positionId:p.id,exitGross:valued?exitGross:null,exitNet:valued?pnlNowPct:null,reason});
      out.closed.push({id:p.id,sym:p.sym,reason,valued});
    }catch(e){out.errors.push({where:'exit',id:p.id,code:e.code||e.message});}
  }
  // 2) look for entries
  const openNow=BOT.positions.filter(x=>x.status==='OPEN');
  const eff=botEffective(cfg);
  let notionalLeft=Math.max(0,eff.maxTotal-openNow.reduce((n,x)=>n+safeNum(x.notional),0));
  let capitalLeft=Math.max(0,eff.capital-openNow.reduce((n,x)=>n+safeNum(x.capitalUsed,requiredBotCapital(x.type,x.notional,cfg.leverage)),0));
  if(!feedHealthy){skip('FEED_UNHEALTHY');return out;}
  if(openNow.length>=cfg.maxOpen){skip('MAX_OPEN_REACHED');return out;}
  const cands=[];
  for(const r of rows.values()){
    const type=String(r.type||'');
    if(r.execState!=='EXECUTABLE'){skip('NOT_EXECUTABLE');continue;}
    if(r.suspect){skip('MAPPING_SUSPECT');continue;}
    if(!rowQuotesValid(r)){skip('NO_QUOTES');continue;}
    if(openNow.filter(x=>String(x.sym)===String(r.sym)).length>=cfg.maxPerSymbol){skip('MAX_PER_SYMBOL');continue;}
    if(!botTypeAllowed(cfg,type)){skip('MARKET_MODE_DISABLED');continue;}
    if(!botVenuesAllowed(cfg,r.longVenue,r.shortVenue)){skip('VENUE_DISABLED');continue;}
    const feePct=rowFeePct(cfg,r);if(feePct==null){skip('FEE_UNKNOWN_VENUE');continue;}
    if(r.execFee!=null&&Math.abs(safeNum(r.execFee,0)-feePct)>FEE_MISMATCH_TOLERANCE_PCT)skip('FEE_CLIENT_MISMATCH');
    const gross=safeNum(r.execGross,safeNum(r.edge,-999)),net=gross-feePct,qAge=safeNum(r.quoteAgeMs,safeNum(r.dataAgeMs,Infinity)),bAge=safeNum(r.bookAgeMs,Infinity);
    if(net<cfg.minNetExec||gross<cfg.minEntryGross||gross>cfg.maxGrossSanityPct||safeNum(r.persistMs,0)<cfg.minPersistenceMs||qAge>cfg.maxAgeMs||bAge>cfg.maxAgeMs||safeNum(r.execSlip,0)>cfg.maxSlippage||safeNum(r.execMaxN,0)<cfg.minDepthUsd*cfg.minDepthCoveragePct/100){skip('GATES');continue;}
    const exitCostPct=rowExitCostPct(r),exp=expectedPnlPct({entryGross:gross,feePct,exitCostPct});
    if(exp<Math.max(cfg.minExpectedPnlPct,cfg.takeProfitNetPct)){skip('EXPECTED_PNL_TOO_LOW');continue;}
    cands.push({r,exp,exitCostPct,gross,net,feePct,qAge,bAge});
  }
  cands.sort((a,b)=>b.exp-a.exp);
  for(const c of cands){
    if(BOT.positions.filter(x=>x.status==='OPEN').length>=cfg.maxOpen)break;
    const r=c.r;
    const sz=botSizeEntry(r,cfg,{notionalLeft,capitalLeft});if(!sz){skip('SIZE');continue;}
    const px=safeNum(rowLegs(r).L?.ask,0);
    try{
      paperOpen({opId:r.id,sym:r.sym,type:r.type,notional:sz.n,entryGross:c.gross,entryNet:c.net,feePct:c.feePct,exitCostPct:c.exitCostPct,slippage:safeNum(r.execSlip)+sz.driftPct,entryPrice:px,direction:r.dir||'',longVenue:r.longVenue||'',shortVenue:r.shortVenue||'',dataAgeMs:safeNum(r.dataAgeMs),quoteAgeMs:c.qAge,bookAgeMs:c.bAge,execState:'EXECUTABLE',execMaxN:safeNum(r.execMaxN),persistMs:safeNum(r.persistMs),reason:'ALL_GATES_PASSED',feedHealthy,signalConfirmed:r.signalConfirmed!==false,whitelistMatch:botWhitelistHit(cfg,r),watchlistMatch:r.watchlistMatch===true,capitalUsed:requiredBotCapital(r.type,sz.n,cfg.leverage)});
      notionalLeft-=sz.n;capitalLeft-=requiredBotCapital(r.type,sz.n,cfg.leverage);out.opened.push({id:r.id,sym:r.sym,notional:sz.n,expectedPnlPct:c.exp});
    }catch(e){if(e.code)skip(e.code);else out.errors.push({where:'entry',id:r.id,code:e.message});}
  }
  BOT.tickDiag={ts:now,feedHealthy,rowsReceived:rows.size,executableRows:execRowsSeen.length,openPositions:BOT.positions.filter(x=>x.status==='OPEN').length,opened:out.opened.length,closed:out.closed.length,skippedThisTick:out.skipped,skippedSinceStart:(()=>{const acc={...(BOT.tickDiag?.skippedSinceStart||{})};for(const [k,v] of Object.entries(out.skipped))acc[k]=(acc[k]||0)+v;return acc;})(),nearMissTopNet:nearMiss};
  return out;
}
function botWhitelistHit(cfg,r){const sym=String(r.sym||'').toUpperCase().replace(/[^A-Z0-9]/g,'');return (cfg.whitelist||[]).map(x=>String(x).toUpperCase()).includes(sym);}

function randomBotScenario(i){const types=['spot','futures','futuresSpot'],venues=BOT_VENUES.map(x=>x[0]),orders=BOT_ORDER_TYPES,sources=['signals','whitelist','watchlist','signals+whitelist','signals+watchlist'];const t=types[Math.floor(seededFrac(i,1)*types.length)],a=venues[Math.floor(seededFrac(i,2)*venues.length)],b=venues[Math.floor(seededFrac(i,3)*venues.length)],oa=orders[Math.floor(seededFrac(i,4)*orders.length)],ob=orders[Math.floor(seededFrac(i,5)*orders.length)],src=sources[Math.floor(seededFrac(i,6)*sources.length)],n=Math.round((50+seededFrac(i,7)*4950)/10)*10,cap=Math.round((1000+seededFrac(i,8)*29000)/100)*100,depth=n*(.75+seededFrac(i,9)*2.5),capitalNeed=requiredBotCapital(t,n,Math.max(1,Math.round(1+seededFrac(i,10)*19)));return {type:t,a,b,oa,ob,source:src,n,cap,depth,capitalNeed,signal:seededFrac(i,11)>.15,white:seededFrac(i,12)>.5,watch:seededFrac(i,13)>.5,orderCap:Math.max(50,Math.round((100+seededFrac(i,14)*1900)/50)*50),coverage:100+Math.floor(seededFrac(i,15)*125),maxNotional:Math.round((500+seededFrac(i,16)*9500)/50)*50};}
function runBotSettingsStress(payload={}){const iterations=Math.max(1000,Math.min(250000,Number(payload.loops)||50000)),stats={iterations,eligible:0,blocked:0,byReason:{},types:{spot:0,futures:0,futuresSpot:0},orderTypes:{MARKET:0,LIMIT:0,IOC_LIMIT:0,FOK_LIMIT:0},source:{},invariantViolations:[]};for(let i=0;i<iterations;i++){const s=randomBotScenario(i);stats.types[s.type]++;stats.orderTypes[s.oa]++;stats.orderTypes[s.ob]++;stats.source[s.source]=(stats.source[s.source]||0)+1;const reasons=[];if(s.a===s.b)reasons.push('SAME_VENUE');if(s.depth<s.n*s.coverage/100)reasons.push('DEPTH_COVERAGE');if(s.n>s.maxNotional)reasons.push('MAX_TOTAL_NOTIONAL');if(s.capitalNeed>s.cap)reasons.push('CAPITAL');if((s.oa==='FOK_LIMIT'||s.ob==='FOK_LIMIT')&&s.n>s.orderCap)reasons.push('FOK_SINGLE_SLICE');if(['whitelist','signals+whitelist'].includes(s.source)&&!s.white)reasons.push('WHITELIST');if(['watchlist','signals+watchlist'].includes(s.source)&&!s.watch)reasons.push('WATCHLIST');if(['signals','signals+whitelist','signals+watchlist'].includes(s.source)&&!s.signal)reasons.push('SIGNAL');if(reasons.length){stats.blocked++;reasons.forEach(r=>stats.byReason[r]=(stats.byReason[r]||0)+1);}else stats.eligible++;}if(stats.eligible+stats.blocked!==iterations)stats.invariantViolations.push('eligible+blocked mismatch');if(Object.values(stats.orderTypes).some(v=>v<=0))stats.invariantViolations.push('order type not exercised');if(Object.keys(stats.source).length<5)stats.invariantViolations.push('candidate sources not exercised');const exitCfg=normalizeBotConfig({takeProfitNetPct:.05,stopLossNetPct:-.2,staleExitMs:30000,maxHoldMin:30});const exitCases=[['tp',.06,100,1,'TAKE_PROFIT'],['sl',-.25,100,1,'STOP_LOSS'],['hold',.02,100,1,'HOLD'],['stale',.02,40000,1,'STALE'],['maxhold',.02,100,31,'MAX_HOLD'],['gone',null,100,1,'OPPORTUNITY_GONE']];for(const [name,pnl,age,hold,exp] of exitCases){const got=botExitDecision({pnlNowPct:pnl,ageMs:age,holdMin:hold,rowExists:name!=='gone',feedHealthy:true},exitCfg);if(got!==exp)stats.invariantViolations.push(`exit_${name}:${got}!=${exp}`);}const dl=botExitDecision({pnlNowPct:.1,ageMs:100,holdMin:1,rowExists:true,feedHealthy:false},exitCfg);if(dl!=='DATA_LOSS')stats.invariantViolations.push('exit_dataloss:'+dl);return {ok:stats.invariantViolations.length===0,stats};}
function runScreenerIntegrationStress(payload={}){const html=fs.readFileSync(HTML,'utf8');const ssSource=fs.readFileSync(path.join(__dirname,'server.mjs'),'utf8');const checks=[];const push=(name,ok,detail='')=>checks.push({name,ok:Boolean(ok),detail});push('main HTML exists',Boolean(HTML));push('Signals tab integration',/function\s+CrossSignalsTab/.test(html)&&/Арбітражний графік/.test(html));push('Watchlist integration',/function\s+WatchlistTab/.test(html));push('Profile integration',/function\s+ProfileView/.test(html));push('Calculator integration',/calcPnlModel|ExecSimulator|InlinePnL/.test(html));push('BotLab integration',/function\s+BotLab/.test(html));push('Whitelist controls',/Whitelist/.test(html)&&/whitelist/.test(html));push('Order type controls',/FOK_LIMIT/.test(html)&&/IOC_LIMIT/.test(html)&&/MARKET/.test(html));push('TP/SL controls',/Take Profit/.test(html)&&/Stop Loss/.test(html)&&/TAKE_PROFIT/.test(ssSource)&&/STOP_LOSS/.test(ssSource));push('Full stress control endpoint',/api\/qa\/full-stress/.test(html));const settings=runBotSettingsStress({loops:Math.max(10000,Math.min(100000,Number(payload.loops)||50000))});push('bot settings stress',settings.ok,JSON.stringify(settings.stats.byReason));const synthetic=[{type:'futures',sym:'BTCUSDT',execState:'EXECUTABLE',execNet:.35,execGross:.5,execSlip:.05,execMaxN:5000,persistMs:6000,quoteAgeMs:300,bookAgeMs:400,a:{venueId:'binance',venue:'Binance',bid:100,ask:100.1},b:{venueId:'bybit',venue:'Bybit',bid:100.6,ask:100.7}}];const matrix=runStrategyMatrix({rows:{futures:synthetic},params:{profile:'balanced',notional:1000,capital:10000}});push('Signals→Bot gate sample',matrix.summary.paperReady===1,'paperReady='+matrix.summary.paperReady);const bad=runStrategyMatrix({rows:{futures:[{...synthetic[0],bookAgeMs:null}]},params:{profile:'balanced',notional:1000,capital:10000}});push('missing book evidence cannot reach PAPER_READY',bad.summary.paperReady===0,'paperReady='+bad.summary.paperReady);const planner=plannerScenarioMatrix().map(sc=>planExecution(sc));push('planner scenario matrix',planner.length>=6&&planner.every(x=>x&&typeof x.status==='string'),'count='+planner.length);const recovery=runRecoveryStress({loops:5000,partialFillPct:15,legRejectPct:10,hedgeFailPct:5,flattenFailPct:5,flattenSlippagePct:.15,notionalPerLeg:1000});push('recovery reconciliation',recovery.ok&&recovery.stats.terminalCount===5000,`terminal=${recovery.stats.terminalCount}`);push('System Health integration',/function\s+SystemHealth/.test(html),'system health tab');push('Adapter endpoint integration',/api\/adapters\/catalog/.test(ssSource),'adapter route');push('Order ledger integration',/bot\/orders/.test(ssSource)&&/orders:\[\]/.test(ssSource),'order ledger');push('Treasury manager integration',/venueCapitalUsd/.test(ssSource)&&/botTreasury/.test(ssSource),'treasury');push('Order lifecycle module',typeof simulateOrderLifecycle==='function'&&typeof reconcileTwoLegs==='function','lifecycle');return {ok:checks.every(x=>x.ok),version:ENGINE_VERSION,generatedAt:Date.now(),checks,settings,integration:{staticChecks:checks.length,passed:checks.filter(x=>x.ok).length}};}


function runGlobalStress(payload={}){
  const loops=Math.max(1000,Math.min(250000,Number(payload.loops)||100000)); const checks=[]; const push=(name,ok,detail='')=>checks.push({name,ok:Boolean(ok),detail});
  const cat=adapterCatalog(); push('adapter catalog',cat.venues.length===5&&cat.liveTrading===false,'venues='+cat.venues.length);
  let lifecycleFailures=0,reconcileFailures=0,fokFailures=0,iocFailures=0;
  for(let i=0;i<loops;i++){
    const type=['MARKET','LIMIT','IOC_LIMIT','FOK_LIMIT'][i%4]; const fill=(i*37)%101; const book=[[100,5],[100.1,5],[100.2,10]]; const r=simulateOrderLifecycle({orderId:'qa_'+i,symbol:'BTCUSDT',side:i%2?'SELL':'BUY',type,requestedQty:5,limitPrice:100.2,book,feePct:.05,fillPct:fill,step:.001,slippageBudgetPct:.5,maxRequotes:2,requotes:i%3});
    const a={filledQty:r.filledQty||0},b={filledQty:(r.filledQty||0)*((i%7===0)?0.6:1)}; const rec=reconcileTwoLegs(a,b,.001);
    if(r.status==='REJECTED'&&type==='FOK_LIMIT'&&fill>=99)fokFailures++; if(type==='IOC_LIMIT'&&r.status!=='FILLED'&&r.status!=='PARTIAL'&&r.status!=='CANCELED'&&r.status!=='REJECTED')iocFailures++;
    if(rec.matchedQty>Math.min(a.filledQty,b.filledQty)+1e-9||rec.residualA<0||rec.residualB<0)reconcileFailures++;
    if(r.requestedQty<0||r.filledQty<0||r.filledQty-r.requestedQty>1e-9)lifecycleFailures++;
  }
  push('order lifecycle property stress',lifecycleFailures===0,`loops=${loops} failures=${lifecycleFailures}`);
  push('two-leg reconciliation stress',reconcileFailures===0,`failures=${reconcileFailures}`);
  push('fok/IOC exercised',fokFailures>0&&iocFailures===0,`fokRejectChecks=${fokFailures}`);
  const planner=plannerScenarioMatrix().map(x=>planExecution(x)); push('execution planner matrix',planner.length>=6&&planner.every(x=>x&&['READY','REDUCED','ABORT'].includes(x.status)),'scenarios='+planner.length);
  const settings=runBotSettingsStress({loops:Math.min(100000,loops)});push('bot settings randomized stress',settings.ok,JSON.stringify(settings.stats?.byReason||{}));
  const rec=runRecoveryStress({loops:Math.min(100000,loops),partialFillPct:25,legRejectPct:12,hedgeFailPct:8,flattenFailPct:6,flattenSlippagePct:.2,notionalPerLeg:1000});push('recovery stress',rec.ok&&rec.stats.terminalCount===Math.min(100000,loops),`terminal=${rec.stats.terminalCount}`);
  const html=fs.readFileSync(HTML,'utf8'); push('main UI static integrity',/function\s+ProfileView/.test(html)&&/function\s+CrossSignalsTab/.test(html)&&/function\s+BotLab/.test(html)&&/function\s+SystemHealth/.test(html),'core components');
  const treasury=botTreasury();push('treasury conservation',treasury.ok&&treasury.allocatedUsd<=treasury.totalCapitalUsd+1e-8,'allocated='+treasury.allocatedUsd+' total='+treasury.totalCapitalUsd);
  return {ok:checks.every(x=>x.ok),version:ENGINE_VERSION,generatedAt:Date.now(),loops,checks,summary:{passed:checks.filter(x=>x.ok).length,total:checks.length,lifecycleFailures,reconcileFailures}};
}

async function fetchJSON(url,timeoutMs=12000,retries=2){
  let lastErr;
  for(let attempt=0;attempt<=retries;attempt++){
    const ac=new AbortController(); const timer=setTimeout(()=>ac.abort(),timeoutMs);
    try{
      const r=await fetch(url,{signal:ac.signal,headers:{'Accept':'application/json','User-Agent':'OkavoBridge/62'}});
      const text=await r.text();
      if(!r.ok){
        const transient=[408,425,429,500,502,503,504].includes(r.status);
        throw Object.assign(new Error(`Upstream HTTP ${r.status}`),{status:r.status,body:text.slice(0,500),transient});
      }
      return JSON.parse(text);
    }catch(e){
      lastErr=e?.name==='AbortError'?Object.assign(new Error(`UPSTREAM_TIMEOUT ${timeoutMs}ms`),{code:'UPSTREAM_TIMEOUT',transient:true}):e;
      const retryable=lastErr?.transient===true||lastErr?.code==='UPSTREAM_TIMEOUT'||/fetch failed|ECONNRESET|ETIMEDOUT|ENOTFOUND/i.test(String(lastErr?.message||''));
      if(!retryable||attempt>=retries)throw lastErr;
      await new Promise(r=>setTimeout(r,250*(2**attempt)));
    }finally{clearTimeout(timer);}
  }
  throw lastErr||new Error('UPSTREAM_ERROR');
}
function chartSpec(venue,kind,symbol,interval,limit){
  const base=String(symbol||'').toUpperCase().replace(/[^A-Z0-9]/g,'').replace(/USDT$/,'');
  if(!base) throw Object.assign(new Error('symbol_required'),{status:400});
  const n=Math.max(20,Math.min(500,Number(limit)||400));
  const iv=String(interval||'15m');
  const ivUpper=iv.replace(/^(\d+)([hdw])$/,(m,a,b)=>a+b.toUpperCase()); // 1h->1H, 4h->4H, 1d->1D, 1w->1W (OKX/Bitget)
  if(venue==='binance') return {url:(kind==='spot'?'https://api.binance.com/api/v3/klines':'https://fapi.binance.com/fapi/v1/klines')+`?symbol=${base}USDT&interval=${encodeURIComponent(iv)}&limit=${n}`,parse:j=>(Array.isArray(j)?j:[]).map(x=>({t:+x[0],o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]}))};
  if(venue==='bybit'){
    const map={'1m':'1','3m':'3','5m':'5','15m':'15','30m':'30','1h':'60','2h':'120','4h':'240','1d':'D','1w':'W'};
    return {url:`https://api.bybit.com/v5/market/kline?category=${kind==='spot'?'spot':'linear'}&symbol=${base}USDT&interval=${map[iv]||'15'}&limit=${n}`,parse:j=>((((j||{}).result||{}).list)||[]).map(x=>({t:+x[0],o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]})).reverse()};
  }
  if(venue==='okx'){
    const inst=kind==='spot'?`${base}-USDT`:`${base}-USDT-SWAP`;
    return {url:`https://www.okx.com/api/v5/market/candles?instId=${encodeURIComponent(inst)}&bar=${encodeURIComponent(ivUpper)}&limit=${Math.min(n,300)}`,parse:j=>(((j||{}).data)||[]).map(x=>({t:+x[0],o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]})).reverse()};
  }
  if(venue==='bitget') return {url:`https://api.bitget.com/api/v3/market/candles?category=${kind==='spot'?'SPOT':'USDT-FUTURES'}&symbol=${base}USDT&interval=${encodeURIComponent(ivUpper)}&limit=${n}`,parse:j=>(((j||{}).data)||[]).map(x=>({t:+x[0],o:+x[1],h:+x[2],l:+x[3],c:+x[4],v:+x[5]})).sort((a,b)=>a.t-b.t)};
  if(venue==='gate') return {url:(kind==='spot'?`https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair=${base}_USDT`:`https://fx-api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=${base}_USDT`)+`&interval=${encodeURIComponent(iv)}&limit=${n}`,parse:j=>(Array.isArray(j)?j:[]).map(x=>Array.isArray(x)?({t:+x[0]*1000,o:+x[5],h:+x[3],l:+x[4],c:+x[2],v:+(x[6]??x[1])}):({t:+x.t*1000,o:+x.o,h:+x.h,l:+x.l,c:+x.c,v:+x.v})).sort((a,b)=>a.t-b.t)};
  throw Object.assign(new Error('unsupported_venue'),{status:400});
}
async function chartKlines(urlObj){
  try{return await fetchJSON(urlObj.url,10000);}catch(first){
    if(urlObj.url.includes('api.binance.com')){
      const alt=urlObj.url.replace('https://api.binance.com','https://data-api.binance.vision');
      try{return await fetchJSON(alt,10000);}catch{}
    }
    throw first;
  }
}


// Публічні ринкові дані, які браузер не може взяти напряму (CORS). Лише ці хости й лише ринкові шляхи.
const PUBLIC_PROXY_RULES=Object.freeze({
  'api.binance.com':/^\/api\/v3\/(klines|depth|ticker)/,'fapi.binance.com':/^\/fapi\/v1\/(klines|depth|ticker|premiumIndex)/,
  'api.bybit.com':/^\/v5\/market\//,'www.okx.com':/^\/api\/v5\/(market|public)\//,'api.bitget.com':/^\/api\/v[23]\/(market|mix\/market|spot\/market)\//,
  'api.gateio.ws':/^\/api\/v4\/(spot|futures\/usdt)\/(candlesticks|order_book|tickers|contracts|funding_rate)/,'fx-api.gateio.ws':/^\/api\/v4\/futures\/usdt\/(candlesticks|order_book|tickers|contracts)/,
  'api.gateeu.com':/^\/api\/v4\/spot\/(candlesticks|order_book|tickers)/
});
function publicProxyTarget(raw){let u;try{u=new URL(String(raw||''));}catch{return null;}if(u.protocol!=='https:'||u.username||u.password||u.port)return null;const rule=PUBLIC_PROXY_RULES[u.hostname];return rule&&rule.test(u.pathname)?u.toString():null;}
function qstr(url,key,def=''){const v=url.searchParams.get(key);return v==null?def:v;}
function orderBookUrl(venue,kind,symbol){
  const m=encodeURIComponent(symbol||''); const k=String(kind||'spot').toLowerCase();
  if(venue==='binance') return {url:k==='spot'?`https://api.binance.com/api/v3/depth?symbol=${m}&limit=100`:`https://fapi.binance.com/fapi/v1/depth?symbol=${m}&limit=100`,parse:j=>({bids:j.bids||[],asks:j.asks||[]})};
  if(venue==='bybit') return {url:`https://api.bybit.com/v5/market/orderbook?category=${k==='spot'?'spot':'linear'}&symbol=${m}&limit=200`,parse:j=>({bids:j?.result?.b||[],asks:j?.result?.a||[]})};
  if(venue==='okx') return {url:`https://www.okx.com/api/v5/market/books?instId=${m}&sz=100`,parse:j=>({bids:j?.data?.[0]?.bids||[],asks:j?.data?.[0]?.asks||[],ts:+(j?.data?.[0]?.ts||Date.now())})};
  if(venue==='bitget') return {url:`https://api.bitget.com/api/v3/market/orderbook?category=${k==='spot'?'SPOT':'USDT-FUTURES'}&symbol=${m}&limit=100`,parse:j=>({bids:j?.data?.bids||[],asks:j?.data?.asks||[]})};
  if(venue==='gate') return {url:k==='spot'?`https://api.gateio.ws/api/v4/spot/order_book?currency_pair=${m}&limit=100`:`https://api.gateio.ws/api/v4/futures/usdt/order_book?contract=${m}&limit=100`,parse:j=>({bids:j?.bids||[],asks:j?.asks||[]})};
  return null;
}
function normalizeOrderBook(raw,venue,kind,base,contractMultiplier,contractMultiplierCcy){
  const k=String(kind||'spot').toLowerCase(), mult=Number(contractMultiplier)||1, ccy=String(contractMultiplierCcy||'').toUpperCase(), bbase=String(base||'').toUpperCase();
  const conv=(x)=>{let p,n;if(Array.isArray(x)){p=Number(x[0]);n=Number(x[1]);}else{p=Number(x?.p);n=Number(x?.s);}if(!Number.isFinite(p)||!Number.isFinite(n)||p<=0||n<0)return null;if(k==='spot')return[p,n];if(venue==='okx')return[p,ccy&&ccy!==bbase?n*mult/p:n*mult];if(venue==='gate')return[p,n*mult];return[p,n];};
  return {bids:(raw.bids||[]).map(conv).filter(Boolean),asks:(raw.asks||[]).map(conv).filter(Boolean),ts:Number(raw.ts)||Date.now(),source:'server-rest',venue,kind:k};
}
const rate=new Map();
function allow(ip,kind,limit,windowMs){
  const key=`${ip}|${kind}`,now=Date.now();
  let a=rate.get(key)||[];
  a=a.filter(t=>now-t<windowMs);
  if(a.length>=limit){rate.set(key,a);return false;}
  a.push(now);rate.set(key,a);return true;
}
setInterval(()=>{const now=Date.now();for(const [k,a] of rate){const b=a.filter(t=>now-t<10*60*1000);if(b.length)rate.set(k,b);else rate.delete(k);}},5*60*1000).unref();

function send(res,code,body,type='application/json; charset=utf-8'){
  res.writeHead(code,{'Content-Type':type,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});
  res.end(type.startsWith('application/json')?JSON.stringify(body):body);
}
function jsonError(res,code,codeName,message,extra={}){
  return send(res,code,{ok:false,error:codeName,message,...extra});
}
function readBuffer(req){
  return new Promise((resolve,reject)=>{
    const chunks=[];let total=0;
    req.on('data',c=>{total+=c.length;if(total>MAX_BODY){reject(Object.assign(new Error('request_too_large'),{status:413}));req.destroy();return;}chunks.push(c);});
    req.on('end',()=>resolve(Buffer.concat(chunks)));
    req.on('error',reject);
  });
}
async function readJson(req){
  const b=await readBuffer(req);
  let j;try{j=JSON.parse(b.toString('utf8')||'{}');}
  catch(e){throw Object.assign(new Error('invalid_json'),{status:400});}
  if(j===null||typeof j!=='object'||Array.isArray(j))throw Object.assign(new Error('json_object_required'),{status:400});
  return j;
}
function cleanContext(ctx){
  const s=JSON.stringify(ctx??{});
  return s.length>180000?s.slice(0,180000)+'\n[context truncated]':s;
}
function extractText(j){
  try{return(j.output||[]).flatMap(x=>x.content||[]).map(x=>x.text||'').filter(Boolean).join('\n')||'';}
  catch{return '';}
}
function openAIError(status,text,kind='AI'){
  let msg='';
  try{
    const j=JSON.parse(text);
    msg=j?.error?.message||j?.message||'';
  }catch{}
  if(status===401) return {status:401,code:'OPENAI_AUTH',message:`${kind}: API key не прийнятий.`};
  if(status===403) return {status:403,code:'OPENAI_FORBIDDEN',message:`${kind}: доступ до API заборонений.`};
  if(status===429) return {status:429,code:'OPENAI_QUOTA_OR_RATE_LIMIT',message:`${kind}: API credits закінчилися або перевищено rate limit. ${msg||''}`.trim()};
  if(status===400) return {status:400,code:'OPENAI_BAD_REQUEST',message:`${kind}: неправильний запит. ${msg||''}`.trim()};
  return {status:502,code:'OPENAI_UPSTREAM',message:`${kind}: OpenAI HTTP ${status}. ${msg||text.slice(0,300)}`.trim()};
}

async function askOpenAI(payload){
  const key=process.env.OPENAI_API_KEY;
  if(!key) throw Object.assign(new Error('OPENAI_API_KEY is not configured. Put it in .env next to server.mjs.'),{status:503,code:'NO_API_KEY'});
  const context=cleanContext(payload.context);
  const history=Array.isArray(payload.history)?payload.history.slice(-10):[];
  const userText=`Поточний контекст скринера (JSON):\n${context}\n\nПитання користувача:\n${String(payload.message||'').slice(0,8000)}`;
  const content=[{type:'input_text',text:userText}];
  if(typeof payload.chartImage==='string'&&payload.chartImage.startsWith('data:image/')) content.push({type:'input_image',image_url:payload.chartImage});
  const input=[{role:'developer',content:SYSTEM},...history.map(x=>({role:x.role==='assistant'?'assistant':'user',content:String(x.content||'').slice(0,5000)})),{role:'user',content}];
  const r=await fetch('https://api.openai.com/v1/responses',{method:'POST',headers:{Authorization:`Bearer ${key}`,'Content-Type':'application/json'},body:JSON.stringify({model:MODEL,input,store:false,max_output_tokens:900})});
  const text=await r.text();
  if(!r.ok) throw Object.assign(new Error(openAIError(r.status,text,'AI').message),openAIError(r.status,text,'AI'));
  const j=JSON.parse(text);
  return {answer:j.output_text||extractText(j)||'Модель не повернула текстову відповідь.',model:j.model||MODEL};
}

function parseMultipart(buf,contentType){
  const m=contentType.match(/boundary=(?:"([^"]+)"|([^;]+))/i);
  if(!m) throw Object.assign(new Error('multipart_boundary_missing'),{status:400});
  const boundary=Buffer.from(`--${m[1]||m[2]}`);
  const out=[];let pos=0;
  while(true){
    const start=buf.indexOf(boundary,pos);if(start<0)break;
    const bodyStart=start+boundary.length;
    if(buf.subarray(bodyStart,bodyStart+2).toString()==='--')break;
    const partStart=buf.subarray(bodyStart,bodyStart+2).toString()==='\r\n'?bodyStart+2:bodyStart;
    const next=buf.indexOf(boundary,partStart);if(next<0)break;
    let part=buf.subarray(partStart,next);if(part.subarray(-2).toString()==='\r\n')part=part.subarray(0,-2);
    const sep=part.indexOf(Buffer.from('\r\n\r\n'));if(sep<0){pos=next;continue;}
    const headers=part.subarray(0,sep).toString('utf8'),data=part.subarray(sep+4);
    const name=(headers.match(/name="([^"]+)"/i)||[])[1]||'';
    const filename=(headers.match(/filename="([^"]*)"/i)||[])[1]||'';
    const ctype=(headers.match(/content-type:\s*([^\r\n]+)/i)||[])[1]||'application/octet-stream';
    out.push({name,filename,contentType:ctype.trim(),data});pos=next;
  }
  return out;
}
async function transcribe(req,res){
  const key=process.env.OPENAI_API_KEY;
  if(!key)return jsonError(res,503,'NO_API_KEY','OPENAI_API_KEY is not configured.');
  const ct=req.headers['content-type']||'';
  if(!ct.includes('multipart/form-data'))return jsonError(res,400,'MULTIPART_REQUIRED','multipart/form-data required');
  const raw=await readBuffer(req),parts=parseMultipart(raw,ct);
  const audio=parts.find(p=>p.name==='audio'),lang=parts.find(p=>p.name==='language');
  if(!audio?.data?.length)return jsonError(res,400,'AUDIO_REQUIRED','audio field is required');
  const form=new FormData();
  form.append('file',new Blob([audio.data],{type:audio.contentType||'audio/webm'}),audio.filename||'voice.webm');
  form.append('model',TRANSCRIBE_MODEL);
  form.append('language',(lang?.data?.toString('utf8').trim()||'uk-UA').split('-')[0]);
  const r=await fetch('https://api.openai.com/v1/audio/transcriptions',{method:'POST',headers:{Authorization:`Bearer ${key}`},body:form});
  const text=await r.text();
  if(!r.ok){const e=openAIError(r.status,text,'STT');throw Object.assign(new Error(e.message),e);}
  const j=JSON.parse(text);
  return send(res,200,{ok:true,text:j.text||'',model:j.model||TRANSCRIBE_MODEL});
}

function qaSelfTest(){
  const checks=[]; const push=(name,ok,detail)=>checks.push({name,ok:Boolean(ok),detail});
  const valid=extractLabCandidates([{id:'qa',ts:Date.now(),settings:{decisionMinNet:0.05,decisionMaxAge:2000,crossFees:{binance:0.05,bybit:0.06}},rows:[],evidence:{rows:[{id:'qa1',sym:'QA',type:'futures',aVenueId:'binance',bVenueId:'bybit',aVenue:'Binance',bVenue:'Bybit',aTs:Date.now(),bTs:Date.now(),aBook:{ts:Date.now(),bids:[[100,100]],asks:[[100,100]],source:'qa'},bBook:{ts:Date.now(),bids:[[100.8,100]],asks:[[101,100]],source:'qa'}}],capturedBooks:2}}],{notionalPerLeg:100,maxSlipPct:0.1});
  push('strict executable fixture',valid.length===1&&valid[0].execState==='EXECUTABLE',JSON.stringify(valid[0]?.execNet??null));
  const noBook=extractLabCandidates([{id:'qa2',ts:Date.now(),settings:{},rows:[],evidence:{rows:[{id:'qa2',sym:'QA2',type:'futures',aVenueId:'binance',bVenueId:'bybit',aVenue:'Binance',bVenue:'Bybit',aTs:Date.now(),bTs:Date.now(),aBook:null,bBook:null}],capturedBooks:0}}],{notionalPerLeg:100,maxSlipPct:0.1});
  push('missing book cannot become executable',noBook.length===0,'candidateCount='+noBook.length);
  const legacyRow={id:'legacy',sym:'QA',type:'futures',a:{venueId:'binance',venue:'Binance',marketSym:'QAUSDT',bid:100,ask:100.1},b:{venueId:'bybit',venue:'Bybit',marketSym:'QAUSDT',bid:100.9,ask:101},execState:'EXECUTABLE',execNet:.69,execMaxN:5000,persistMs:6000,quoteAgeMs:500,bookAgeMs:null};
  const legacyEval=evaluateStrategyRows([legacyRow],resolveStrategyParams({params:{profile:'balanced'}}));
  push('legacy executable without book age blocked',legacyEval.counts.paperReady===0,'paperReady='+legacyEval.counts.paperReady);
  push('null numeric sentinel preserved',safeNum(null,Infinity)===Infinity,'safeNum(null,Infinity)='+safeNum(null,Infinity));
  const whole=planExecution({targetNotional:105,maxSlippagePct:2,buySide:'A',books:{a:{asks:[[10,10]],bids:[[9.9,10]]},b:{asks:[[10.5,10]],bids:[[10.2,10]]}},ruleA:{venue:'A',qtyStep:1,minQty:1,minNotional:5,maxOrderQty:100,maxOrders:5},ruleB:{venue:'B',qtyStep:.01,minQty:.01,minNotional:5,maxOrderQty:100,maxOrders:5}});
  push('whole-vs-fractional quantity alignment',whole.ok&&whole.commonStep===1&&whole.executableQty===10&&whole.status==='REDUCED',JSON.stringify({step:whole.commonStep,qty:whole.executableQty,status:whole.status}));
  const matrix=plannerScenarioMatrix();
  push('execution planner factor matrix',matrix.length>=6&&matrix.some(x=>x.name==='ONE_LEG_THIN')&&matrix.some(x=>x.name==='MAX_ORDER_SPLIT'),'scenarios='+matrix.length);
  const src=fs.readFileSync(path.join(__dirname,'server.mjs'),'utf8'); const blocked=LIVE_ORDER_ENABLED===false&&/live-order'&&req\.method==='POST'&&!LIVE_ORDER_ENABLED\) return jsonError\(res,423/.test(src); push('live-order hard block',blocked,'LIVE_ORDER_ENABLED=false and route guarded');
  const rec=runRecoveryStress({loops:1000,partialFillPct:15,legRejectPct:10,hedgeFailPct:5,flattenFailPct:5,flattenSlippagePct:.15,notionalPerLeg:1000});
  push('recovery stress invariants',rec.ok,JSON.stringify(rec.stats));
  push('recovery terminal reconciliation',rec.stats.terminalCount===1000,'terminal='+rec.stats.terminalCount);
  push('max body',MAX_BODY>=12*1024*1024,MAX_BODY+' bytes');
  return {ok:checks.every(x=>x.ok),version:ENGINE_VERSION,generatedAt:Date.now(),checks};
}

const SYSTEM=`Ти — AI Trading Copilot усередині Okavo Bridge. Пояснюй дані скринера, роби арифметичні сценарії та risk/execution checklists без гарантій прибутку, прогнозів або команд купити/продати. Не вигадуй відсутні дані. Відповідай українською, коротко й структуровано. Для Futures↔Spot базово: N=C/(1+1/L), Spot=N, Futures margin=N/L; окремо попереджай про borrow/margin buffer для short Spot. EXEC — це статус моделі скринера, а не гарантія реального виконання. Voice-режим відповідає коротко й використовує вже відомі параметри діалогу.`;

const ALLOWED_HOSTS=new Set([`127.0.0.1:${PORT}`,`localhost:${PORT}`,`[::1]:${PORT}`,`${HOST}:${PORT}`]);
function requestGuard(req,res){
  const host=String(req.headers.host||'').toLowerCase();
  if(!ALLOWED_HOSTS.has(host)){jsonError(res,403,'BAD_HOST','Host header not allowed');return false;}
  if(req.method==='POST'){
    const origin=req.headers.origin;
    if(origin&&!ALLOWED_HOSTS.has(origin.replace(/^https?:\/\//,'').toLowerCase())){jsonError(res,403,'BAD_ORIGIN','Cross-origin POST blocked');return false;}
    const ct=String(req.headers['content-type']||''),hasBody=Number(req.headers['content-length']||0)>0||Boolean(req.headers['transfer-encoding']);
    if(hasBody&&!/^(application\/json|multipart\/form-data)/i.test(ct)){jsonError(res,415,'JSON_REQUIRED','Content-Type must be application/json');return false;}
  }
  return true;
}
const server=http.createServer(async(req,res)=>{
  if(!requestGuard(req,res))return;
  const ip=req.socket.remoteAddress||'local';
  const url=new URL(req.url||'/',`http://${HOST}:${PORT}`);
  try{
    if(req.method==='OPTIONS')return send(res,204,{});
    if(url.pathname==='/api/health'&&req.method==='GET'){
      return send(res,200,{ok:true,version:ENGINE_VERSION,buildId:BUILD_ID,uptimeSec:Math.floor((Date.now()-startedAt)/1000),model:MODEL,transcribeModel:TRANSCRIBE_MODEL,hasKey:Boolean(process.env.OPENAI_API_KEY),voiceTranscription:Boolean(process.env.OPENAI_API_KEY),node:process.version,host:HOST,port:PORT});
    }
    if(url.pathname==='/api/public'&&req.method==='GET'){const target=publicProxyTarget(url.searchParams.get('url'));if(!target)return jsonError(res,400,'PUBLIC_URL_NOT_ALLOWED','Дозволені лише публічні ринкові адреси бірж');try{return send(res,200,await fetchJSON(target,12000));}catch(e){return jsonError(res,502,'PUBLIC_UPSTREAM_FAILED',String(e?.message||e).slice(0,200));}}
    if(url.pathname==='/api/fees'&&req.method==='GET')return send(res,200,{ok:true,unit:'percent per leg',table:FEE_TABLE});
    if(url.pathname==='/api/orderbook'&&req.method==='GET'){
      const venue=qstr(url,'venue'),kind=qstr(url,'kind','spot'),symbol=qstr(url,'symbol'),base=qstr(url,'base'),cm=qstr(url,'contractMultiplier','1'),ccy=qstr(url,'contractMultiplierCcy','');
      if(!venue||!symbol)return jsonError(res,400,'ORDERBOOK_BAD_REQUEST','venue і symbol обов’язкові');
      const spec=orderBookUrl(venue,kind,symbol); if(!spec)return jsonError(res,400,'ORDERBOOK_VENUE_UNSUPPORTED','Непідтримувана біржа');
      try{const j=await fetchJSON(spec.url,12000);const out=normalizeOrderBook(spec.parse(j),venue,kind,base,cm,ccy);if(out.bids.length===0||out.asks.length===0)return jsonError(res,502,'ORDERBOOK_EMPTY',`Порожній стакан: ${venue} ${symbol}`,{venue,symbol,kind});return send(res,200,out);}catch(e){return jsonError(res,502,'ORDERBOOK_UPSTREAM',`Orderbook ${venue} ${symbol}: ${e.message||'upstream error'}`,{venue,symbol,kind});}
    }
    if(url.pathname==='/api/klines'&&req.method==='GET'){
      const venue=String(url.searchParams.get('venue')||'').toLowerCase();
      const kind=String(url.searchParams.get('kind')||'fut').toLowerCase()==='spot'?'spot':'fut';
      const symbol=String(url.searchParams.get('symbol')||'');
      const interval=String(url.searchParams.get('interval')||'15m');
      try{
        const spec=chartSpec(venue,kind,symbol,interval,url.searchParams.get('limit'));
        const raw=await chartKlines(spec),data=spec.parse(raw).filter(x=>x.t>0&&x.c>0);
        if(!data.length)return jsonError(res,502,'NO_KLINES','Exchange returned no candle data.');
        return send(res,200,{ok:true,venue,kind,symbol:symbol.toUpperCase(),interval,data,serverTs:Date.now()});
      }catch(e){
        return jsonError(res,e.status||502,'CHART_UPSTREAM',e.message||'Chart data unavailable',{venue,kind,symbol:symbol.toUpperCase()});
      }
    }
    if(url.pathname==='/api/ai'&&req.method==='POST'){
      if(!allow(ip,'ai',30,60*1000))return jsonError(res,429,'LOCAL_RATE_LIMIT','Too many AI requests. Try again in a moment.');
      return send(res,200,await askOpenAI(await readJson(req)));
    }
    if(url.pathname==='/api/transcribe'&&req.method==='POST'){
      if(!allow(ip,'stt',20,60*1000))return jsonError(res,429,'LOCAL_RATE_LIMIT','Too many transcription requests. Try again in a moment.');
      return await transcribe(req,res);
    }

    if(url.pathname==='/api/lab/strategy-matrix'&&req.method==='POST'){ const payload=await readJson(req); return send(res,200,runStrategyMatrix(payload)); }
    if(url.pathname==='/api/lab/state'&&req.method==='GET') return send(res,200,labSnapshot());
    if(url.pathname==='/api/qa/selftest'&&req.method==='GET') return send(res,200,qaSelfTest());
    if(url.pathname==='/api/system/health'&&req.method==='GET') return send(res,200,globalSystemHealth());
    if(url.pathname==='/api/adapters/catalog'&&req.method==='GET') return send(res,200,adapterCatalog());
    if(url.pathname==='/api/clock/state'&&req.method==='GET') return send(res,200,botClockState());
    if(url.pathname==='/api/bot/orders'&&req.method==='GET') return send(res,200,{ok:true,...botOrderLedger()});
    if(url.pathname==='/api/bot/treasury'&&req.method==='GET') return send(res,200,{ok:true,...botTreasury()});
    if(url.pathname==='/api/bot/quality'&&req.method==='GET') return send(res,200,{ok:true,...botExecutionQuality()});
    if(url.pathname==='/api/lab/snapshot'&&req.method==='POST'){
      if(!allow(ip,'lab-snapshot',120,60*1000))return jsonError(res,429,'LOCAL_RATE_LIMIT','Too many lab snapshots.');
      return send(res,200,{ok:true,snapshot:addLabSnapshot(await readJson(req))});
    }
    if(url.pathname==='/api/lab/run'&&req.method==='POST'){
      if(!allow(ip,'lab-run',20,60*1000))return jsonError(res,429,'LOCAL_RATE_LIMIT','Too many lab runs.');
      return send(res,200,runLabScenario(await readJson(req)));
    }
    if(url.pathname==='/api/lab/reset'&&req.method==='POST'){
      LAB={...LAB_DEFAULT,startedAt:Date.now(),updatedAt:Date.now(),snapshots:[],runs:[],events:[]};saveLab();return send(res,200,labSnapshot());
    }
    if(url.pathname==='/api/lab/export'&&req.method==='GET'){
      return send(res,200,{ok:true,version:ENGINE_VERSION,exportedAt:Date.now(),lab:LAB});
    }
    if(url.pathname==='/api/qa/execution-plan'&&req.method==='POST'){
      const body=await readJson(req); return send(res,200,{ok:true,version:ENGINE_VERSION,plan:genericPlannerFixture(body||{})});
    }
    if(url.pathname==='/api/qa/execution-matrix'&&req.method==='POST'){
      const body=await readJson(req); const scenarios=plannerScenarioMatrix();
      const out=scenarios.map(sc=>({name:sc.name,plan:planExecution(sc),partial70_100:simulatePartialFill(planExecution(sc),70,100)}));
      return send(res,200,{ok:true,version:ENGINE_VERSION,count:out.length,scenarios:out});
    }
    if(url.pathname==='/api/qa/partial-fill'&&req.method==='POST'){
      const body=await readJson(req); const plan=genericPlannerFixture(body||{}); return send(res,200,{ok:true,version:ENGINE_VERSION,plan,partial:simulatePartialFill(plan,safeNum(body?.fillA,100),safeNum(body?.fillB,100))});
    }
    if(url.pathname==='/api/bot/state'&&req.method==='GET') return send(res,200,botSnapshot());
    if(url.pathname==='/api/bot/connections'&&req.method==='GET') return send(res,200,botConnections());
    if(url.pathname==='/api/bot/config'&&req.method==='POST'){
      const body=await readJson(req); const wasRunning=BOT.running; BOT.config=normalizeBotConfig({...BOT.config,...(body.config||body)}); BOT.mode='paper'; BOT.running=wasRunning; saveBot(); return send(res,200,{...botSnapshot(),liveDisabled:true});
    }
    if(url.pathname==='/api/bot/start'&&req.method==='POST'){
      BOT.mode='paper'; BOT.config=normalizeBotConfig(BOT.config||{}); BOT.running=true; BOT.tickDiag=null; saveBot();botEvent('PAPER_START');return send(res,200,botSnapshot());
    }
    if(url.pathname==='/api/bot/stop'&&req.method==='POST'){
      BOT.running=false;saveBot();botEvent('PAPER_STOP');return send(res,200,botSnapshot());
    }
    if(url.pathname==='/api/bot/reset'&&req.method==='POST'){
      BOT={...BOT_DEFAULT,config:normalizeBotConfig(BOT_DEFAULT_CONFIG),updatedAt:Date.now()};saveBot();return send(res,200,botSnapshot());
    }
    if(url.pathname==='/api/bot/tick'&&req.method==='POST'){const b=await readJson(req);return send(res,200,botTick(b));}
    if(url.pathname==='/api/bot/paper-open'&&req.method==='POST') return send(res,200,paperOpen(await readJson(req)));
    if(url.pathname==='/api/qa/full-stress'&&req.method==='POST') return send(res,200,runScreenerIntegrationStress(await readJson(req)));
    if(url.pathname==='/api/qa/recovery-stress'&&req.method==='POST') return send(res,200,runRecoveryStress(await readJson(req)));
    if(url.pathname==='/api/qa/order-lifecycle'&&req.method==='POST'){const b=await readJson(req);return send(res,200,{ok:true,plan:b.plan||null,result:simulateOrderLifecycle(b.order||{})});}
    if(url.pathname==='/api/qa/global-stress'&&req.method==='POST') return send(res,200,runGlobalStress(await readJson(req)));
    if(url.pathname==='/api/bot/paper-close'&&req.method==='POST') return send(res,200,paperClose(await readJson(req)));
    if(url.pathname==='/api/bot/live-order'&&req.method==='POST'&&!LIVE_ORDER_ENABLED) return jsonError(res,423,'LIVE_BLOCKED','Live exchange orders are blocked in PRE-LIVE QA. First complete permission/testnet/recovery gates.');
    if(req.method==='GET'&&(url.pathname.startsWith('/vendor/')||url.pathname.startsWith('/app/'))){
      // Лише перелічені файли з тек vendor і app (без підтек і без '..').
      const dir=url.pathname.startsWith('/app/')?'app':'vendor',name=url.pathname.slice(dir.length+2);
      if(!(dir==='app'?APP_FILES:VENDOR_FILES).has(name))return jsonError(res,404,'NOT_FOUND','not_found');
      res.writeHead(200,{'Content-Type':'text/javascript; charset=utf-8','Cache-Control':'max-age=3600','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});
      return res.end(fs.readFileSync(path.join(__dirname,dir,name)));
    }
    if(req.method==='GET'&&Object.hasOwn(PWA_FILES,url.pathname.slice(1))){
      const name=url.pathname.slice(1);
      res.writeHead(200,{'Content-Type':PWA_FILES[name],'Cache-Control':'max-age=3600','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});
      return res.end(fs.readFileSync(path.join(__dirname,name)));
    }
    if(req.method==='GET'&&(url.pathname==='/'||url.pathname.endsWith('.html'))){
      const file=url.pathname==='/'?HTML:path.join(__dirname,path.basename(url.pathname));
      if(file!==HTML)return jsonError(res,404,'NOT_FOUND','not_found');
      const data=fs.readFileSync(HTML);
      res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});
      return res.end(data);
    }
    return jsonError(res,404,'NOT_FOUND','not_found');
  }catch(e){
    if(!e.status||e.status>=500)console.error(e);
    return jsonError(res,e.status||500,e.code||'SERVER_ERROR',e.message||'server_error');
  }
});
const serverReadyUrl=`http://${HOST}:${PORT}`;
server.on('error',(err)=>{
  if(err?.code==='EADDRINUSE'){
    console.error(`PORT_IN_USE: ${serverReadyUrl}`);
    console.error('Choose another PORT or close the process using this port.');
  } else {
    console.error('SERVER_ERROR',err);
  }
  process.exitCode=1;
});
if(!process.env.CS_NO_LISTEN)server.listen(PORT,HOST,()=>console.log(`Okavo Bridge v63.0: ${serverReadyUrl} · AI: ${MODEL} · STT: ${TRANSCRIBE_MODEL} · BOT: PAPER ONLY (server-side engine) · LAB: LIVE DATA + EVIDENCE`));

export {publicProxyTarget,FEE_TABLE,rowFeePct,legFeePct,botTick,paperOpen,paperClose,normalizeBotConfig,botSnapshot,botExitDecision,markExitGross,positionPnlPct,expectedPnlPct,rowExitCostPct,botEffective,BOT_DEFAULT_CONFIG,botTreasury,botOrderLedger,runRecoveryStress,runBotSettingsStress,runScreenerIntegrationStress,runGlobalStress,runStrategyMatrix,qaSelfTest,server,requiredBotCapital};
export function __botTestReset(cfg={}){BOT={...BOT_DEFAULT,config:normalizeBotConfig({...BOT_DEFAULT_CONFIG,...cfg}),positions:[],fills:[],orders:[],cooldowns:{},events:[],stats:{consecLosses:0},pausedUntil:0};BOT.running=true;return BOT;}
export function __botTestState(){return BOT;}
