import {spawn} from 'node:child_process';
const port=8826, cwd=process.cwd();
const child=spawn(process.execPath,['server.mjs'],{cwd,env:{...process.env,PORT:String(port),HOST:'127.0.0.1'},stdio:['ignore','pipe','pipe']});
let logs=''; child.stdout.on('data',d=>logs+=d); child.stderr.on('data',d=>logs+=d);
const base=`http://127.0.0.1:${port}`; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function req(path,method='GET',body){const r=await fetch(base+path,{method,headers:body?{'content-type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});const t=await r.text();let j;try{j=JSON.parse(t)}catch{j={raw:t}}return {status:r.status,j};}
try{
 for(let i=0;i<50;i++){try{if((await fetch(base+'/api/health')).ok)break}catch{}await sleep(100)}
 const health=await req('/api/health');
 const self=await req('/api/qa/selftest');
 const full=await req('/api/qa/full-stress','POST',{loops:50000});
 if(!health.j.ok||!self.j.ok||!full.j.ok) throw new Error(JSON.stringify({health,self,full}));
 console.log(JSON.stringify({ok:true,health:self.j.version,full:full.j},null,2));
} catch(e){console.error(e.message);console.error(logs);process.exitCode=1} finally {child.kill()}
