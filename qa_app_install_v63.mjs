// Okavo Bridge v63: встановлення як програми (manifest, значки), онлайн-версія для GitHub Pages
// (лише файли сторінки, без сервера) і поведінка сторінки без локального сервера.
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn } from 'node:child_process';
import { buildPolicy } from './tools/csp.mjs';
import { buildPages, PAGE_FILES } from './tools/build_pages.mjs';

const html = fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8');
let n = 0; const fails = []; const ok = (c, m) => { n++; if (!c) fails.push(m); };
const pngSize = (f) => { const b = fs.readFileSync(f); return b.toString('ascii', 1, 4) === 'PNG' ? [b.readUInt32BE(16), b.readUInt32BE(20)] : null; };

// A. опис програми й значки
const man = JSON.parse(fs.readFileSync('manifest.webmanifest', 'utf8'));
ok(man.name.startsWith('Okavo Bridge') && man.short_name === 'Okavo Bridge', 'manifest names the app Okavo Bridge');
ok(man.display === 'standalone' && man.start_url === './' && man.scope === './', 'opens as its own window from the app folder');
ok(man.lang === 'uk', 'manifest language is Ukrainian');
for (const ic of man.icons) ok(fs.existsSync(ic.src), 'icon file exists: ' + ic.src);
ok(JSON.stringify(pngSize('icon-192.png')) === '[192,192]' && JSON.stringify(pngSize('icon-512.png')) === '[512,512]', 'PNG icons have the declared sizes');
ok(man.icons.some((i) => i.sizes === '512x512') && man.icons.some((i) => i.sizes === '192x192'), 'both install sizes are present');
ok(/Okavo Bridge/.test(man.description) || man.description.length > 20, 'manifest has a description');

// B. сторінка підключає опис і значки; CSP дозволяє лише свій manifest
ok(html.includes('<link rel="manifest" href="manifest.webmanifest">'), 'page links the manifest');
ok(html.includes('<link rel="apple-touch-icon" href="icon-192.png">') && html.includes('<meta name="theme-color" content="#0B0D12">'), 'iPhone icon and theme colour');
const policy = buildPolicy(html);
ok(/manifest-src 'self'/.test(policy), 'CSP allows only our own manifest');
ok(html.includes(`content="${policy}"`), 'CSP in the page is current');

// C. без локального сервера: плашка, бот лише на ПК, лабораторія в браузері
ok(html.includes("const LOCAL_SERVER=typeof location!=='undefined'&&/^https?:$/.test(location.protocol)&&['localhost','127.0.0.1','[::1]'].includes(location.hostname);"), 'local server means localhost only');
ok(html.includes("tab==='bot'&&(LOCAL_SERVER?ce(BotLab"), 'paper bot opens only with the local server');
ok(/Паперовий бот — у версії для ПК/.test(html) && /Онлайн-версія: скрінер, сигнали й сповіщення/.test(html), 'online version explains what is PC-only');
ok(html.includes('const isFileMode=!LOCAL_SERVER;'), 'Test Lab keeps data in the browser without the server');
ok(html.includes('(()=>{if(!LOCAL_SERVER)return;fetch(location.origin+\'/api/fees\')'), 'fee table is asked only from the local server');

// D. збірка онлайн-версії: рівно файли сторінки, без сервера й секретів
const out = fs.mkdtempSync(path.join(os.tmpdir(), 'pages-'));
buildPages(out);
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.relative(out, path.join(d, e.name))]));
const built = walk(out).sort();
ok(JSON.stringify(built) === JSON.stringify(['.nojekyll', 'index.html', ...PAGE_FILES].sort()), 'site has exactly the page files');
ok(!built.some((f) => /server\.mjs|\.env|launcher|qa_|state|\.bat$|tools\//.test(f)), 'no server, env, launcher, tests or bot state online');
ok(fs.readFileSync(path.join(out, 'index.html'), 'utf8') === html, 'index.html is the page unchanged');
const pagesYml = fs.readFileSync('.github/workflows/pages.yml', 'utf8');
ok(/run_all_qa\.mjs --fast[\s\S]*build_pages\.mjs[\s\S]*deploy-pages/.test(pagesYml), 'workflow tests before it publishes');
ok(/branches: \[main\]/.test(pagesYml) && /path: _site/.test(pagesYml), 'workflow publishes _site from main only');
ok(/_site\//.test(fs.readFileSync('.gitignore', 'utf8')), '_site is not committed');

// E. локальний сервер віддає опис і значки з правильним типом, інше — ні
{
  const PORT = 8900 + Math.floor(Math.random() * 90), B = `http://127.0.0.1:${PORT}`, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'csp63-'));
  const proc = spawn('node', ['server.mjs'], { env: { ...process.env, PORT: String(PORT), CS_STATE_DIR: dir }, stdio: 'ignore' });
  try {
    for (let i = 0; i < 50; i++) { try { if ((await fetch(B + '/api/health')).ok) break; } catch (_) {} await new Promise((r) => setTimeout(r, 100)); }
    const types = { '/manifest.webmanifest': 'application/manifest+json', '/icon.svg': 'image/svg+xml', '/icon-192.png': 'image/png', '/icon-512.png': 'image/png' };
    for (const [p, t] of Object.entries(types)) { const r = await fetch(B + p); ok(r.status === 200 && (r.headers.get('content-type') || '').startsWith(t), 'server serves ' + p); }
    for (const p of ['/icon-1024.png', '/package.json', '/.env', '/crypto_screener_logo_v3.svg', '/manifest.webmanifest/x', '/toString', '/__proto__'])
      ok((await fetch(B + p)).status === 404, 'server refuses ' + p);
  } finally { proc.kill(); }
}

if (fails.length) { console.log(fails.map((f) => 'FAIL ' + f).join('\n')); process.exit(1); }
console.log(`app install/pages: ${n} checks PASS`);
