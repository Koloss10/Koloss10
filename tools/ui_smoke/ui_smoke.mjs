// Real-UI smoke test: loads the shipped HTML in jsdom (React/Chart.js UMD from npm instead of the CDN), real local server, synthetic exchange data.
import { JSDOM, ResourceLoader, VirtualConsole } from 'jsdom'; import { fileURLToPath } from 'node:url'; import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const HERE=path.dirname(fileURLToPath(import.meta.url));const ROOT=process.argv[2]||path.resolve(HERE,'../..'); const PORT=8600+Math.floor(Math.random()*90); const B=`http://127.0.0.1:${PORT}`;
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'csui-'));
const FLAG=path.join(dir,'market.flag');fs.writeFileSync(FLAG,'dislocated');
const srv=spawn('node',['--import',path.join(HERE,'mock_exchange.mjs'),'server.mjs'],{cwd:ROOT,env:{...process.env,PORT:String(PORT),CS_STATE_DIR:dir,CS_MOCK_FLAG:FLAG},stdio:['ignore','pipe','pipe']});let srvErr='';srv.stderr.on('data',d=>srvErr+=d);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
for(let i=0;i<60;i++){try{if((await fetch(B+'/api/health')).ok)break;}catch(_){}await sleep(100);}
const NM=path.join(HERE,'node_modules');const LOCAL={'react.production.min.js':NM+'/react/umd/react.production.min.js','react-dom.production.min.js':NM+'/react-dom/umd/react-dom.production.min.js','chart.umd.js':NM+'/chart.js/dist/chart.umd.js','vendor/supabase.js':path.join(HERE,'fake-supabase.js')}; // підставна база: тест уже «увійшов»
class RL extends ResourceLoader{fetch(url,opts){const k=Object.keys(LOCAL).find(x=>url.endsWith(x));if(k)return Promise.resolve(fs.readFileSync(LOCAL[k]));if(url.startsWith('https://fonts.'))return Promise.resolve(Buffer.from(''));return super.fetch(url,opts);}}
// ---- synthetic exchange data (30 symbols, two venues with a live spread)
const SYMS=Array.from({length:30},(_,i)=>({s:'C'+i+'USDT',p:[0.5,3,25,180,2500,60000][i%6]*(1+i*.01)}));
const reqSeen=new Set();const tickLog={n:0,skipped:{}};const unmatched=new Set();let tick=0;let conv=false;const pBy=(i)=>SYMS[i].p*(1+(conv?0:((i%6)-2)*0.0016));const idx=(sym)=>SYMS.findIndex(x=>x.s===sym);
const book=(mid,n=40)=>{const bids=[],asks=[];for(let k=0;k<n;k++){const q=(30000/mid).toFixed(6);bids.push([(mid*(1-0.00005-k*0.0001)).toFixed(8),q]);asks.push([(mid*(1+0.00005+k*0.0001)).toFixed(8),q]);}return {bids,asks};};const wob=(i)=>1+Math.sin(tick/3+i)*.0025;
const J=o=>new Response(JSON.stringify(o),{status:200,headers:{'Content-Type':'application/json'}});
function exchange(url){tick++;reqSeen.add(url.replace(/https?:\/\//,'').replace(/\?.*/,'').slice(0,70));
  {const m=url.match(/[?&]symbol=([A-Z0-9]+)/);const i=m?idx(m[1]):-1;
   if(i>=0&&/binance\.com.*\/depth/.test(url)){const b=book(SYMS[i].p);return J({lastUpdateId:1,E:Date.now(),T:Date.now(),bids:b.bids,asks:b.asks});}
   if(i>=0&&/bybit\.com\/v5\/market\/orderbook/.test(url)){const b=book(pBy(i));return J({retCode:0,result:{s:m[1],b:b.bids,a:b.asks,ts:Date.now(),u:1}});}}
  if(url.includes('api.binance.com/api/v3/ticker/price'))return J(SYMS.map((x,i)=>({symbol:x.s,price:String(x.p)})));
  if(url.includes('fapi/v1/premiumIndex'))return J(SYMS.map((x,i)=>({symbol:x.s,markPrice:String(x.p),lastFundingRate:String((i%7-3)*0.0001),nextFundingTime:Date.now()+3600e3})));
  if(url.includes('fapi/v1/ticker/24hr'))return J(SYMS.map(x=>({symbol:x.s,quoteVolume:'90000000'})));
  if(url.includes('fapi/v1/fundingRate?'))return J(Array.from({length:100},(_,i)=>({fundingTime:Date.now()-(100-i)*288e5,fundingRate:'0.0001'})));
  if(url.includes('fapi/v1/fundingInfo'))return J([{symbol:'C1USDT',fundingIntervalHours:4},{symbol:'C2USDT',fundingIntervalHours:1}]);
  if(url.includes('fapi/v1/ticker/bookTicker'))return J(SYMS.map((x,i)=>({symbol:x.s,bidPrice:String(x.p*.99995),askPrice:String(x.p*1.00005)})));
  if(url.includes('api.binance.com/api/v3/ticker/bookTicker'))return J(SYMS.map(x=>({symbol:x.s,bidPrice:String(x.p*.9999),askPrice:String(x.p*1.0001)})));
  if(url.includes('bybit.com/v5/market/tickers?category=spot'))return J({result:{list:SYMS.map((x,i)=>({symbol:x.s,lastPrice:String(pBy(i)),bid1Price:String(pBy(i)*.99995),ask1Price:String(pBy(i)*1.00005)}))}});
  if(url.includes('bybit.com/v5/market/tickers?category=linear'))return J({result:{list:SYMS.map((x,i)=>({symbol:x.s,lastPrice:String(pBy(i)),bid1Price:String(pBy(i)*.99995),ask1Price:String(pBy(i)*1.00005),fundingRate:String((i%5-2)*0.0001),nextFundingTime:String(Date.now()+3600e3),turnover24h:'50000000'}))}});
  if(url.includes('instruments-info'))return J({result:{list:SYMS.map(x=>({symbol:x.s,fundingInterval:'480',status:'Trading'}))}});
  unmatched.add(url.replace(/\?.*/,'').replace(/https?:\/\//,'').slice(0,90));return new Response('{}',{status:404});
}
const errors=[],warnings=[];const vc=new VirtualConsole();vc.on('jsdomError',e=>errors.push('jsdomError: '+String(e.message||e).slice(0,200)));vc.on('error',(...a)=>errors.push('console.error: '+a.join(' ').slice(0,200)));
// основні перевірки йдуть на «Старому» вигляді (таблиці й теми); нові вигляди перевіряються окремо в кінці
const openApp=look=>JSDOM.fromURL(B+'/?build=v60.1',{runScripts:'dangerously',resources:new RL(),pretendToBeVisual:true,virtualConsole:vc,beforeParse(w){
  w.localStorage.setItem('csp_v9_look',JSON.stringify(look));
  w.fetch=(url,o)=>{url=String(url);if(url.endsWith('/api/bot/tick')){return fetch(B+url.replace(B,''),o).then(async r=>{const c=r.clone();try{const j=await c.json();const body=JSON.parse(o.body);tickLog.n++;tickLog.lastRows=body.rows.length;tickLog.feed=body.feedHealthy;for(const [k,v] of Object.entries(j.skipped||{}))tickLog.skipped[k]=(tickLog.skipped[k]||0)+v;if(body.rows[0])tickLog.sample=body.rows.filter(x=>x.execState==='EXECUTABLE')[0]||body.rows[0];}catch(_){}return r;});}return url.startsWith(B)||url.startsWith('/')?fetch(url.startsWith('/')?B+url:url,o):Promise.resolve(exchange(url));};
  w.WebSocket=class{constructor(){setTimeout(()=>this.onerror&&this.onerror(new Error('ws disabled')),50);}send(){}close(){}addEventListener(){}removeEventListener(){}};
  w.matchMedia=w.matchMedia||(()=>({matches:false,addListener(){},removeListener(){},addEventListener(){},removeEventListener(){}}));
  w.ResizeObserver=class{observe(){}unobserve(){}disconnect(){}};w.IntersectionObserver=class{observe(){}unobserve(){}disconnect(){}};
  w.HTMLCanvasElement.prototype.getContext=function(){return new Proxy({canvas:this,measureText:()=>({width:10}),createLinearGradient:()=>({addColorStop(){}}),getImageData:()=>({data:[]})},{get:(t,k)=>k in t?t[k]:()=>{},set:()=>true});};
  w.addEventListener('error',e=>errors.push('window.onerror: '+(e.message||'')+' @'+(e.filename||'').split('/').pop()+':'+e.lineno));
  w.addEventListener('unhandledrejection',e=>errors.push('unhandledrejection: '+String(e.reason?.message||e.reason).slice(0,200)));
  w.scrollTo=()=>{};w.Audio=class{play(){return Promise.resolve()}pause(){}};w.AudioContext=class{createOscillator(){return {connect(){},start(){},stop(){},frequency:{value:0}}}createGain(){return {connect(){},gain:{value:0,setValueAtTime(){},exponentialRampToValueAtTime(){}}}}};
}});
const dom=await openApp('classic');
const w=dom.window,doc=w.document;const result={};
await sleep(1500); result.splashShownFirst=!!doc.querySelector('.csp-splash-card')||'gone-before-check';
await sleep(9000); result.splashGoneAfterLoad=!doc.querySelector('.csp-splash-card');
result.appMounted=doc.body.textContent.length>500; result.title=doc.title;
result.navButtons=[...doc.querySelectorAll('.csp-nav-btn')].length; result.sideRail=!!doc.querySelector('.csp-side-rail');
const rows=doc.querySelectorAll('table tbody tr').length; result.fundingTableRows=rows;
// visit every nav tab
const tabs=[...doc.querySelectorAll('.csp-nav-btn')];const visited=[];
for(let i=0;i<tabs.length;i++){const cur=[...doc.querySelectorAll('.csp-nav-btn')][i];if(!cur)continue;const label=cur.textContent.trim().slice(0,18);const before=errors.length;cur.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(700);visited.push(`${label}:${errors.length-before===0?'ok':'ERR+'+(errors.length-before)}:${doc.body.textContent.length}ch`);}
result.tabsVisited=visited;
// per-tab data rows
const tabList=[...doc.querySelectorAll('.csp-nav-btn')];result.rowsPerTab={};
for(let i=0;i<tabList.length;i++){const t=[...doc.querySelectorAll('.csp-nav-btn')][i];t.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(600);result.rowsPerTab[t.textContent.trim().slice(0,16)]=doc.querySelectorAll('table tbody tr').length;}
// ---- Bot tab: press "Запустити PAPER" and let the UI drive /api/bot/tick against the synthetic market
const botTab=[...doc.querySelectorAll('.csp-nav-btn')].find(b=>/Bot/i.test(b.textContent));botTab.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(1500);
const ft=[...doc.querySelectorAll('.csp-nav-btn')].find(b=>/Ф'ючерс↔Ф/.test(b.textContent));ft&&ft.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(1200);
result.futStatusCounts={};[...doc.querySelectorAll('td')].map(td=>td.textContent).filter(t=>/ · (EXEC|REJECT|NO BOOK|NO DEPTH|EST)$/.test(t)).forEach(t=>{const k=t.split(' · ').pop();result.futStatusCounts[k]=(result.futStatusCounts[k]||0)+1;});
result.futFirstRows=[...doc.querySelectorAll('table tbody tr')].slice(0,3).map(tr=>[...tr.children].map(td=>td.textContent.trim().slice(0,24)).join(' | '));
result.reqLog=[...reqSeen].slice(0,25);botTab.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(1500);
result.diagTextBeforeStart=(doc.body.textContent.match(/Діагностика останнього тіку[\s\S]{0,200}/)||[''])[0];
const startBtn=[...doc.querySelectorAll('button')].find(b=>/Запустити PAPER/.test(b.textContent));result.startButtonFound=!!startBtn;result.startDisabled=startBtn&&startBtn.disabled;
const liveBtn=[...doc.querySelectorAll('button')].find(b=>/LIVE \(blocked\)/.test(b.textContent));result.liveButtonBlockedLabel=!!liveBtn;
startBtn&&startBtn.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(1500);result.afterStartServerRunning=(await (await fetch(B+'/api/bot/state')).json()).running;result.uiErrText=[...doc.querySelectorAll('div')].map(d=>d.textContent).find(t=>/HTTP|Error|помилк/i.test(t)&&t.length<120)||null;
let opened=0,phase='dislocated';const timeline=[];
let calm=0;for(let t=0;t<75;t++){await sleep(1000);const stt=await (await fetch(B+'/api/bot/state')).json();const open=stt.positions.filter(p=>p.status==='OPEN').length,cl=stt.positions.filter(p=>p.status==='CLOSED').length;opened=Math.max(opened,stt.positions.length);
  if(t%10===9)timeline.push(`t=${t+1}s ${phase} running=${stt.running} open=${open} closed=${cl}`);
  if(phase==='converged'&&cl>0&&open===0){calm++;if(calm>=6)break;}
  if(phase==='dislocated'&&open>0&&t>5){conv=true;phase='converged';fs.writeFileSync(FLAG,'conv');}}
await sleep(3000);result.diagTextAfterStart=(doc.body.textContent.match(/Діагностика останнього тіку[\s\S]{0,260}/)||[''])[0];
const fin=await (await fetch(B+'/api/bot/state')).json();const cl=fin.positions.filter(p=>p.status==='CLOSED');
result.bot={timeline,positionsOpenedTotal:fin.positions.length,closed:cl.length,exitReasons:cl.reduce((m,p)=>(m[p.exitReason]=(m[p.exitReason]||0)+1,m),{}),realizedPnlUsd:+cl.reduce((n,p)=>n+p.realizedPnl,0).toFixed(3),sampleClosed:cl.slice(0,3).map(p=>({sym:p.sym,type:p.type,notional:p.notional,entryGross:+p.entryGross.toFixed(3),exitGross:+p.exitGross.toFixed(3),exit:p.exitReason,valuation:p.exitValuation,pnlUsd:+p.realizedPnl.toFixed(3)})),lastEvents:(fin.events||[]).slice(-4).map(e=>e.type||e.t||'')};
result.serverBot={running:fin.running,mode:fin.mode};result.tickLog=tickLog;result.tickDiag=fin.tickDiag;result.finalCfg=(await (await fetch(B+'/api/bot/state')).json()).config;
// theme switching through the settings panel (rail button "Профіль / Налаштування")
const settingsBtn=[...doc.querySelectorAll('button,div,span')].find(e=>/Профіль \/ Налаштування/.test(e.getAttribute&&e.getAttribute('title')||''));
result.railTitles=[...doc.querySelectorAll('[title]')].map(e=>e.getAttribute('title')).filter(t=>/Налашт|Профіл|Settings|тем/i.test(t)).slice(0,8);
if(settingsBtn){settingsBtn.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(800);}
{const sb=[...doc.querySelectorAll('button')].find(b=>/^⚙️Налаштування/.test(b.textContent.trim()));sb&&sb.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(800);}
result.buttonsAfterSettings=[...doc.querySelectorAll('button')].map(b=>b.textContent.trim().slice(0,22)).filter(Boolean).slice(0,90);
const names=['Midnight Gold','Emerald Ledger','Navy Prism','Aqua Circuit','Mono Edge','Vector Pulse','Quantum Prism','Темна','Сіра','Термінал','Navy','Amber','Світла','Контраст','Океан'];
const themeBtns=[...doc.querySelectorAll('button')].filter(b=>names.some(n=>b.textContent.includes(n))&&b.textContent.length<40);result.themeButtonsFound=themeBtns.length;let themed=0;const bgs=new Set();
for(const b of themeBtns.slice(0,20)){const before=errors.length;b.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));await sleep(250);bgs.add(w.getComputedStyle(doc.body).backgroundColor+'|'+(doc.querySelector('[style*="background"]')?.style.background||'').slice(0,20));if(errors.length>before)result.themeSwitchError=b.textContent;else themed++;}
result.themesSwitchedWithoutError=themed;
result.lookButtons=[...doc.querySelectorAll('.ok-looks button')].length;
// нові вигляди: сторінка відкривається, є зв'язки, нижнє меню і паперовий бот
result.looks={};
for(const look of ['mist','clean','simple']){
  const before=errors.length,d2=await openApp(look),w2=d2.window,d=w2.document;await sleep(9000);
  const click=async el=>{el&&el.dispatchEvent(new w2.MouseEvent('click',{bubbles:true}));await sleep(900);};
  const r={rows:d.querySelectorAll(look==='clean'?'table tbody tr':'.ok-row').length,menu:d.querySelectorAll('.csp-side-rail .csp-side-btn').length,app:d.querySelector('.csp-app')?.className};
  if(look!=='clean'){await click(d.querySelector('.ok-row-main'));r.detail=!!d.querySelector('.ok-detail');}
  {const b=[...d.querySelectorAll('.okc-mode button')].find(x=>/Монета \+ Short/.test(x.textContent));await click(b);await sleep(1500);
   r.carry=d.querySelectorAll('.okc .ok-row').length;r.carryHist=[...d.querySelectorAll('.okc .ok-note')].filter(x=>/у середньому за 30 дн/.test(x.textContent)).length;
   await click(d.querySelector('.okc .ok-row-main'));r.carryDetail=/Витрати окупляться/.test(d.querySelector('.okc .ok-detail')?.textContent||'');}
  await click(d.querySelector('.csp-side-btn[title="Бот"]'));
  r.bot=look==='clean'?/PAPER ONLY/.test(d.body.textContent):!!d.querySelector('.ok-bot .ok-btn');
  r.errors=errors.length-before;result.looks[look]=r;w2.close();
}
result.unmatchedUrls=[...unmatched].slice(0,12);result.errors=[...new Set(errors)].slice(0,12);result.errorCount=errors.length;result.serverStderr=srvErr.trim().slice(0,300)||'(clean)';

const fails=[];const A=(c,m)=>{if(!c)fails.push(m);};
A(result.splashGoneAfterLoad,'splash did not disappear');A(result.appMounted,'app not mounted');A(result.sideRail,'side rail missing');
A(result.errorCount===0,'JS errors: '+JSON.stringify(result.errors));A(/clean/.test(result.serverStderr),'server stderr: '+result.serverStderr);
A(result.tabsVisited.every(x=>/:ok:/.test(x)),'a tab raised errors');A(result.fundingTableRows>0,'no funding rows');
A(Object.entries(result.rowsPerTab).filter(([k])=>/Спот|Ф'ючерс|Базис|Фандінг/.test(k)).every(([,v])=>v>0),'a data tab is empty');
A(result.startButtonFound&&result.afterStartServerRunning===true,'bot did not start from the UI');A(result.liveButtonBlockedLabel,'LIVE not shown as blocked');
A(result.bot.closed>=1,'bot never traded');A(!('OPPORTUNITY_GONE' in result.bot.exitReasons),'converged position lost its mark');A((result.bot.exitReasons.TAKE_PROFIT||0)>=1,'no TAKE_PROFIT after convergence');
A(result.bot.sampleClosed.every(p=>p.valuation==='MARKED'&&p.pnlUsd>0),'closed positions not marked/profitable on converged market');
A(new Set(result.bot.sampleClosed.map(p=>p.sym)).size===result.bot.sampleClosed.length,'duplicate symbol exposure');
A(result.themeButtonsFound>=10&&result.themesSwitchedWithoutError===result.themeButtonsFound&&!result.themeSwitchError,'theme switching problem');
A(result.lookButtons===4,'look switcher missing');
A(Object.entries(result.looks).every(([k,r])=>r.rows>0&&r.menu>=5&&r.bot&&r.errors===0&&r.carry>0&&r.carryHist>0&&r.carryDetail&&(k==='clean'||r.detail)),'new look broken: '+JSON.stringify(result.looks));
result.failures=fails;
w.close();srv.kill('SIGTERM');
console.log(JSON.stringify({...result,unmatchedUrls:undefined,reqLog:undefined,buttonsAfterSettings:undefined,railTitles:undefined},null,1));console.log(fails.length?'UI SMOKE: FAIL\n'+fails.join('\n'):'UI SMOKE: PASS');process.exit(fails.length?1:0);
