// Runs every QA script sequentially. Usage: node run_all_qa.mjs [--fast] [--ui]  (--fast skips the 24h bot simulation, ~1 min; --ui runs the real-UI test, needs `cd tools/ui_smoke && npm install` once)
import { spawnSync } from 'node:child_process'; import fs from 'node:fs';
const fast=process.argv.includes('--fast'); let bad=0;
for(const f of fs.readdirSync('.').filter(x=>/^qa_.*\.mjs$/.test(x)).sort()){
  if(fast&&f==='qa_bot_sim_v60.mjs')continue;
  const t=Date.now(),r=spawnSync('node',[f],{encoding:'utf8',timeout:280000});
  const ok=r.status===0;if(!ok)bad++;console.log(`${ok?'PASS':'FAIL'}  ${f.padEnd(38)} ${((Date.now()-t)/1000).toFixed(1)}s`);if(!ok)console.log((r.stderr||r.stdout).split('\n').slice(0,6).join('\n'));
}
if(process.argv.includes('--ui'))for(const f of ['ui_smoke.mjs','auth_smoke.mjs']){const t=Date.now(),r=spawnSync('node',[f],{cwd:'tools/ui_smoke',encoding:'utf8',timeout:290000});const ok=r.status===0;if(!ok)bad++;console.log(`${ok?'PASS':'FAIL'}  tools/ui_smoke/${f.padEnd(22)}${((Date.now()-t)/1000).toFixed(1)}s`);if(!ok)console.log((r.stdout+r.stderr).split('\n').slice(-8).join('\n'));}
console.log(bad?`\n${bad} FAILED`:'\nALL QA PASS');process.exit(bad?1:0);
