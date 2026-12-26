import fs from 'node:fs';
import { spawn } from 'node:child_process';
import http from 'node:http';

const html = fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html','utf8');
const checks=[]; const push=(name,ok,detail='')=>checks.push({name,ok:Boolean(ok),detail});
push('version label', /v\d+(\.\d+)? GLOBAL ARBITRAGE ENGINE/.test(html));
push('file-mode detection (no local server: from disk or online)', /const isFileMode=!LOCAL_SERVER;/.test(html)&&/const LOCAL_SERVER=typeof location!=='undefined'&&\/\^https\?:\$\/\.test\(location\.protocol\)/.test(html));
push('local Lab state', /crypto_screener_lab_v59_4/.test(html));
push('local synthetic runner', /const runLocal=payload=>/.test(html)&&/sourceMode:'SYNTHETIC_QA'/.test(html));
push('no snapshot gate in runner', !/if\(!snaps\.length\)\{const c=await capture\(\)/.test(html));
push('advanced buttons not blocked by snapshot count', !/disabled:busy\|\|!snaps\.length/.test(html));
push('file-mode export', /crypto_screener_lab_local\.json/.test(html));
push('server synthetic fallback', /sourceMode='SYNTHETIC_QA'/.test(fs.readFileSync('server.mjs','utf8')));
const mjs=fs.readdirSync('.').filter(x=>x.endsWith('.mjs'));
for(const f of mjs){
  const {status}=await new Promise(resolve=>{const p=spawn(process.execPath,['--check',f]);p.on('close',code=>resolve({status:code}));});
  push('syntax '+f,status===0);
}

const PORT=8799;
const child=spawn(process.execPath,['server.mjs'],{env:{...process.env,PORT:String(PORT),HOST:'127.0.0.1'},stdio:'ignore'});
await new Promise(r=>setTimeout(r,900));
async function get(path,opts={}){return await new Promise((resolve,reject)=>{const req=http.request({hostname:'127.0.0.1',port:PORT,path,method:opts.method||'GET',headers:{'content-type':'application/json'}},res=>{let b='';res.on('data',d=>b+=d);res.on('end',()=>resolve({status:res.statusCode,json:JSON.parse(b||'{}')}));});req.on('error',reject);if(opts.body)req.write(JSON.stringify(opts.body));req.end();});}
const scenarios=['baseline','latency','slippage','partial','leg-reject','stale','depth','combined'];
let passed=0;
for(const scenario of scenarios){const r=await get('/api/lab/run',{method:'POST',body:{scenario,loops:100,notionalPerLeg:1000,latencyMs:350,extraSlipPct:.05,partialFillPct:70,legRejectPct:10,hedgePenaltyPct:.15}});const ok=r.status===200&&r.json?.sourceMode==='SYNTHETIC_QA'&&r.json?.stats?.samples===100;push('server '+scenario,ok,`status=${r.status} source=${r.json?.sourceMode} samples=${r.json?.stats?.samples}`);if(ok)passed++;}
child.kill('SIGTERM');
const out={ok:checks.every(x=>x.ok),scenariosPassed:passed,scenariosTotal:scenarios.length,checks};
console.log(JSON.stringify(out,null,2));
process.exit(out.ok?0:1);
