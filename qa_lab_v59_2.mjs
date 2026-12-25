import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {rmSync,existsSync} from 'node:fs';
import path from 'node:path';
const port=8897; const state=path.resolve('lab_state_v56.json');
try{if(existsSync(state))rmSync(state,{force:true});}catch{}
const child=spawn(process.execPath,['server.mjs'],{cwd:process.cwd(),env:{...process.env,PORT:String(port),HOST:'127.0.0.1'},stdio:['ignore','pipe','pipe']});
let logs=''; child.stdout.on('data',d=>logs+=d); child.stderr.on('data',d=>logs+=d);
const base=`http://127.0.0.1:${port}`; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function req(path,method='GET',body){const r=await fetch(base+path,{method,headers:body?{'content-type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});const t=await r.text();let j;try{j=JSON.parse(t)}catch{j={raw:t}};return{status:r.status,j};}
try{
  for(let i=0;i<60;i++){try{if((await fetch(base+'/api/health')).ok)break}catch{}await sleep(100)}
  const h=await req('/api/health'); assert.equal(h.status,200);
  const scenarios=[
    ['baseline',{}],['latency',{latencyMs:350}],['slippage',{extraSlipPct:.05}],['partial',{partialFillPct:70}],
    ['leg-reject',{legRejectPct:10,hedgePenaltyPct:.15}],['stale',{}],['depth',{}],
    ['combined',{latencyMs:350,extraSlipPct:.05,partialFillPct:70,legRejectPct:10,hedgePenaltyPct:.15}]
  ];
  const results=[];
  for(const [scenario,extra] of scenarios){const r=await req('/api/lab/run','POST',{scenario,loops:250,notionalPerLeg:1000,...extra});assert.equal(r.status,200);assert.equal(r.j.sourceMode,'SYNTHETIC_QA');assert.equal(r.j.stats.samples,250);assert.ok(r.j.stats.executable+r.j.stats.rejected===250);results.push({scenario,sourceMode:r.j.sourceMode,samples:r.j.stats.samples,executable:r.j.stats.executable,rejected:r.j.stats.rejected,reasons:r.j.stats.reasons});}
  assert.ok(results.find(x=>x.scenario==='leg-reject').rejected>0);
  assert.equal(results.find(x=>x.scenario==='stale').rejected,250);
  assert.ok(results.find(x=>x.scenario==='depth').rejected>0);
  console.log(JSON.stringify({ok:true,version:h.j.version,scenarios:results},null,2));
}catch(e){console.error(e.stack||e);console.error(logs);process.exitCode=1}
finally{child.kill();try{if(existsSync(state))rmSync(state,{force:true});}catch{}}
