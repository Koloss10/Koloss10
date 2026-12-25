// HTTP-level smoke + fuzz + load test against a real server process (isolated state dir).
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const PORT=8900+Math.floor(Math.random()*90),B=`http://127.0.0.1:${PORT}`,dir=fs.mkdtempSync(path.join(os.tmpdir(),'csh-'));
const start=()=>spawn('node',['server.mjs'],{env:{...process.env,PORT:String(PORT),CS_STATE_DIR:dir},stdio:['ignore','pipe','pipe']});
let proc=start();let stderr='';proc.stderr.on('data',d=>stderr+=d);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
for(let i=0;i<50;i++){try{if((await fetch(B+'/api/health')).ok)break;}catch(_){}await sleep(100);}
const fails=[];const bad=(m)=>{fails.push(m);};
const J={'Content-Type':'application/json'};
const GET=['/api/health','/api/system/health','/api/qa/selftest','/api/bot/state','/api/bot/connections','/api/bot/orders','/api/bot/treasury','/api/bot/quality','/api/adapters/catalog','/api/clock/state','/api/lab/state','/api/lab/export'];
const POST_QA=[['/api/qa/full-stress',{loops:3000}],['/api/qa/global-stress',{loops:3000}],['/api/qa/recovery-stress',{loops:2000}],['/api/qa/execution-matrix',{}],['/api/lab/strategy-matrix',{}]];
let n=0,t0=Date.now();
for(const g of GET){const r=await fetch(B+g);n++;if(r.status>=500)bad(`GET ${g} -> ${r.status}`);}
for(const [p,b] of POST_QA){const r=await fetch(B+p,{method:'POST',headers:J,body:JSON.stringify(b)});n++;const j=await r.json().catch(()=>({}));if(r.status>=500||j.ok===false)bad(`POST ${p} -> ${r.status} ok=${j.ok}`);}
// garbage payloads on every POST route: must be 2xx/4xx, never 5xx, never crash
const POSTS=['/api/bot/config','/api/bot/start','/api/bot/stop','/api/bot/reset','/api/bot/tick','/api/bot/paper-open','/api/bot/paper-close','/api/bot/live-order','/api/lab/snapshot','/api/lab/run','/api/lab/strategy-matrix','/api/lab/reset','/api/qa/execution-plan','/api/qa/order-lifecycle','/api/qa/partial-fill'];
const junk=['{','[]','null','"str"','123','{"rows":"x"}','{"rows":[null,1,"a",{"id":5,"execState":"EXECUTABLE","a":null}]}','{"positionId":{"$ne":1}}','{"config":{"maxOpen":"NaN","capitalUsd":-1,"leverage":0,"takeProfitNetPct":"abc"}}','{"notional":1e999,"opId":"x","sym":"y","execState":"EXECUTABLE"}',JSON.stringify({a:{b:{c:{d:{e:[]}}}}}),JSON.stringify({rows:Array.from({length:3000},(_,i)=>({id:'r'+i,execState:'EXECUTABLE',execNet:Infinity,execGross:-Infinity,persistMs:1e12}))})];
for(const p of POSTS)for(const b of junk){try{const r=await fetch(B+p,{method:'POST',headers:J,body:b});n++;if(r.status>=500)bad(`FUZZ ${p} ${b.slice(0,40)} -> ${r.status}`);}catch(e){bad(`FUZZ ${p} connection failed: ${e.message}`);}}
{const r=await fetch(B+'/api/bot/tick',{method:'POST',headers:J,body:'x'.repeat(13*1024*1024)}).catch(e=>({status:'conn-reset'}));n++;if(![413,'conn-reset'].includes(r.status))bad('oversize body not rejected: '+r.status);}
if((await fetch(B+'/api/health')).status!==200)bad('server unhealthy after fuzz');
// CSRF guard must not break the UI's body-less POSTs (start/stop/reset send no body and no Content-Type)
for(const p of ['/api/bot/reset','/api/bot/start','/api/bot/stop','/api/lab/reset']){const r=await fetch(B+p,{method:'POST'});n++;if(r.status!==200)bad(`body-less POST ${p} -> ${r.status} (UI would break)`);}
{const r=await fetch(B+'/api/bot/config',{method:'POST',headers:{'Content-Type':'text/plain'},body:'{"config":{}}'});n++;if(r.status!==415)bad('text/plain POST with body must be 415, got '+r.status);}
{const r=await fetch(B+'/api/bot/stop',{method:'POST',headers:{Origin:'https://evil.example'}});n++;if(r.status!==403)bad('cross-origin body-less POST must be 403, got '+r.status);}
// bot end-to-end over HTTP with default config (this path used to be dead: DATA_LOSS_KILL_SWITCH)
await fetch(B+'/api/bot/reset',{method:'POST',headers:J,body:'{}'});await fetch(B+'/api/bot/start',{method:'POST',headers:J,body:'{}'});
const row=(id,net)=>({id,sym:'BTC',type:'futures',a:{venue:'Binance',venueId:'binance',bid:99.99,ask:100.0},b:{venue:'Bybit',venueId:'bybit',bid:100.6,ask:100.61},longVenue:'Binance',shortVenue:'Bybit',dir:'x',edge:.6,execGross:.55,execNet:net,execFee:.105,execSlip:.02,execMaxN:9000,execState:'EXECUTABLE',quoteAgeMs:300,bookAgeMs:400,dataAgeMs:400,persistMs:9000});
let r1=await (await fetch(B+'/api/bot/tick',{method:'POST',headers:J,body:JSON.stringify({rows:[row('futures:BTC:binance:bybit',.445)],feedHealthy:true})})).json();
if(r1.opened.length!==1)bad('default-config bot did not open a valid opportunity: '+JSON.stringify(r1));
let r2=await (await fetch(B+'/api/bot/tick',{method:'POST',headers:J,body:JSON.stringify({rows:[],feedHealthy:true})})).json();
if(!r2.closed.some(c=>c.reason==='OPPORTUNITY_GONE'))bad('vanished row not closed conservatively');
// load: 4000 concurrent-ish ticks + reads
const load=async()=>{const rows=Array.from({length:60},(_,i)=>row('futures:S'+i+':binance:bybit',Math.random()*.6));const rs=await Promise.all(Array.from({length:40},()=>fetch(B+'/api/bot/tick',{method:'POST',headers:J,body:JSON.stringify({rows,feedHealthy:true})}).then(r=>r.status)));n+=40;rs.forEach(s=>{if(s>=500)bad('load 5xx '+s);});};
const tL=Date.now();for(let i=0;i<100;i++)await load();const loadMs=Date.now()-tL;
// persistence + restart: state must be valid JSON, bot must come back STOPPED with data intact
await sleep(800);const bf=path.join(dir,'bot_state_v57.json');let st;try{st=JSON.parse(fs.readFileSync(bf,'utf8'));}catch(e){bad('bot state file invalid: '+e.message);}
const beforePos=st?.positions?.length||0;proc.kill('SIGTERM');await sleep(600);proc=start();for(let i=0;i<50;i++){try{if((await fetch(B+'/api/health')).ok)break;}catch(_){}await sleep(100);}
const after=await (await fetch(B+'/api/bot/state')).json();
if(after.running)bad('bot auto-resumed after restart');if((after.positions?.length||0)!==beforePos)bad(`positions lost across restart ${beforePos}->${after.positions?.length}`);
proc.kill('SIGTERM');
console.log(JSON.stringify({requests:n,seconds:+((Date.now()-t0)/1000).toFixed(1),tickLoad:`4000 ticks x 60 rows in ${(loadMs/1000).toFixed(1)}s`,positionsPersisted:beforePos,serverStderr:stderr.trim().slice(0,200)||'(clean)'},null,1));
if(fails.length){console.log('FAILURES:\n'+[...new Set(fails)].slice(0,15).join('\n'));process.exit(1);}console.log('HTTP STRESS: PASS');process.exit(0);
