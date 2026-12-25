import {spawn} from 'node:child_process';
const port=8812;const child=spawn(process.execPath,['server.mjs'],{cwd:process.cwd(),env:{...process.env,PORT:String(port),HOST:'127.0.0.1'},stdio:['ignore','pipe','pipe']});let logs='';child.stdout.on('data',d=>logs+=d);child.stderr.on('data',d=>logs+=d);const base=`http://127.0.0.1:${port}`;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function req(p,o={}){const r=await fetch(base+p,{...o,headers:{'content-type':'application/json',...(o.headers||{})}});const t=await r.text();let j;try{j=JSON.parse(t)}catch{j={raw:t}}return{status:r.status,j}}
for(let i=0;i<50;i++){try{if((await fetch(base+'/api/health')).ok)break}catch{}await sleep(100)}
const now=Date.now();
function book(depthPerLevel,levels=25){const asks=Array.from({length:levels},(_,i)=>[100+i*.02,depthPerLevel]);const bids=Array.from({length:levels},(_,i)=>[101-i*.02,depthPerLevel]);return {ts:now,source:'qa',asks,bids};}
async function seed(depthPerLevel){const A=book(depthPerLevel),B={...book(depthPerLevel),asks:A.asks.map(([p,q])=>[p+1,q]),bids:A.bids.map(([p,q])=>[p+1,q])}; const payload={ts:now,activeTab:'lab',crossRows:{},evidence:{ts:now,settings:{decisionMaxAge:2000,decisionMinNet:.01,crossFees:{binance:.05,bybit:.06}},rows:[{id:'cap',sym:'BTC',full:'BTCUSDT',type:'futures',longVenue:'Binance',shortVenue:'Bybit',aVenueId:'binance',bVenueId:'bybit',aVenue:'Binance',bVenue:'Bybit',aMarketSym:'BTCUSDT',bMarketSym:'BTCUSDT',aTs:now,bTs:now,persistMs:10000,persistPct:100,aBook:A,bBook:B}],capturedBooks:2}};return req('/api/lab/snapshot',{method:'POST',body:JSON.stringify(payload)})}
try{
 const rows=[];
 for(const d of [5,25,100]){await req('/api/lab/reset',{method:'POST'});await seed(d);const arr=[];for(const n of [100,500,1000,2500,5000,10000]){const r=await req('/api/lab/run',{method:'POST',body:JSON.stringify({scenario:'baseline',loops:1,notionalPerLeg:n,maxSlipPct:.1})});arr.push({n,exec:r.j.stats.executable,reject:r.j.stats.rejected,reasons:r.j.stats.reasons});}rows.push({depthPerLevel:d,arr});}
 console.log(JSON.stringify({ok:true,rows},null,2));
}catch(e){console.error(e.message);console.error(logs);process.exitCode=1}finally{child.kill()}
