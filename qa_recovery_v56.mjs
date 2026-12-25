import {spawn} from 'node:child_process';
const port=8814;const child=spawn(process.execPath,['server.mjs'],{cwd:process.cwd(),env:{...process.env,PORT:String(port),HOST:'127.0.0.1'},stdio:['ignore','pipe','pipe']});let logs='';child.stdout.on('data',d=>logs+=d);child.stderr.on('data',d=>logs+=d);const base=`http://127.0.0.1:${port}`;const sleep=ms=>new Promise(r=>setTimeout(r,ms));async function req(p,o={}){const r=await fetch(base+p,{...o,headers:{'content-type':'application/json',...(o.headers||{})}});const t=await r.text();let j;try{j=JSON.parse(t)}catch{j={raw:t}}return{status:r.status,j}};for(let i=0;i<60;i++){try{if((await fetch(base+'/api/health')).ok)break}catch{}await sleep(100)}
try{
 const h=await req('/api/health');const qa=await req('/api/qa/selftest');
 const cases=[
  {name:'clean',partialFillPct:0,legRejectPct:0,hedgeFailPct:0,flattenFailPct:0},
  {name:'partial',partialFillPct:25,legRejectPct:0,hedgeFailPct:0,flattenFailPct:0},
  {name:'leg-reject',partialFillPct:0,legRejectPct:10,hedgeFailPct:0,flattenFailPct:0},
  {name:'recovery-fail',partialFillPct:25,legRejectPct:20,hedgeFailPct:20,flattenFailPct:20},
  {name:'worst',partialFillPct:90,legRejectPct:50,hedgeFailPct:25,flattenFailPct:50},
  {name:'micro',partialFillPct:50,legRejectPct:5,hedgeFailPct:1,flattenFailPct:1,notionalPerLeg:100}
 ];
 const out=[];for(const c of cases){const r=await req('/api/qa/recovery-stress',{method:'POST',body:JSON.stringify({loops:100000,flattenSlippagePct:.15,notionalPerLeg:c.notionalPerLeg||1000,...c})});if(r.status!==200||!r.j.ok)throw new Error(c.name+' fail '+JSON.stringify(r.j));if(r.j.stats.terminalCount!==100000)throw new Error(c.name+' terminal mismatch');if(r.j.stats.failedRecoveryRatePct>100)throw new Error(c.name+' bad rate');out.push({name:c.name,terminal:r.j.stats.terminalCount,open:r.j.stats.open,flattened:r.j.stats.flattened,failedRecovery:r.j.stats.recoveryFailures,aborted:r.j.stats.aborted,hedgeRequired:r.j.stats.hedgeRequired,recoverySuccess:r.j.stats.recoverySuccessRatePct,recoveryFailureRate:r.j.stats.failedRecoveryRatePct,residual:r.j.stats.residualNotional});}
 console.log(JSON.stringify({ok:true,version:h.j.version,selftest:qa.j.ok,cases:out},null,2));
}catch(e){console.error(e.message);console.error(logs);process.exitCode=1}finally{child.kill()}
