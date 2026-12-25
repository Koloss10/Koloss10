import { spawn, execFileSync } from 'node:child_process';
import { createServer } from 'node:net';
import { readFileSync, appendFileSync, existsSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const HOST = '127.0.0.1';
const BASE_PORT = 8787;
const MAX_PORT = 8797;
const REQUIRED_VERSION = 'v60.2';
const REQUIRED_BUILD = 'v60.2-20260921-bot-diagnostics';
const LOG = join(__dirname, 'server_start.log');
const serverFile = join(__dirname, 'server.mjs');
const htmlFile = join(__dirname, 'crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html');

function println(s='') { process.stdout.write(String(s) + '\n'); }
function log(s='') { try { appendFileSync(LOG, `[${new Date().toISOString()}] ${s}\n`, 'utf8'); } catch {} }
function isFree(port) {
  return new Promise((resolve) => {
    const srv = createServer();
    const done = (free) => { try { srv.close(); } catch {} resolve(free); };
    srv.once('error', () => done(false));
    srv.once('listening', () => done(true));
    srv.listen({ host: HOST, port });
  });
}
async function health(port) {
  try {
    const r = await fetch(`http://${HOST}:${port}/api/health`, { signal: AbortSignal.timeout(1800) });
    const j = await r.json();
    return r.ok && j?.ok === true && String(j.version || '').startsWith(REQUIRED_VERSION) && String(j.buildId || '') === REQUIRED_BUILD;
  } catch { return false; }
}
async function pickPort() {
  for (let p = BASE_PORT; p <= MAX_PORT; p++) {
    if (await health(p)) return { port: p, existing: true };
    if (await isFree(p)) return { port: p, existing: false };
  }
  return null;
}
function openBrowser(url) {
  try {
    if (process.platform === 'win32') {
      spawn('cmd.exe', ['/c', 'start', '', url], { detached: true, stdio: 'ignore', windowsHide: true }).unref();
    } else if (process.platform === 'darwin') {
      spawn('open', [url], { detached: true, stdio: 'ignore' }).unref();
    } else {
      spawn('xdg-open', [url], { detached: true, stdio: 'ignore' }).unref();
    }
  } catch (e) { log(`OPEN_BROWSER_ERROR ${e.message}`); }
}
function spawnServer(port) {
  const env = { ...process.env, PORT: String(port), HOST };
  try { writeFileSync(LOG, '', 'utf8'); } catch {}
  log(`START requested on ${HOST}:${port}`);
  const child = spawn(process.execPath, [serverFile], {
    cwd: __dirname,
    env,
    detached: process.platform === 'win32',
    stdio: ['ignore', 'pipe', 'pipe'],
    windowsHide: false
  });
  child.stdout?.on('data', b => log(String(b).trimEnd()));
  child.stderr?.on('data', b => log(String(b).trimEnd()));
  child.on('error', e => log(`SPAWN_ERROR ${e.stack || e.message}`));
  child.on('exit', (code, signal) => log(`SERVER_EXIT code=${code} signal=${signal || ''}`));
  child.unref();
  return child;
}
async function waitForHealth(port, ms=30000) {
  const started = Date.now();
  while (Date.now() - started < ms) {
    if (await health(port)) return true;
    await new Promise(r => setTimeout(r, 500));
  }
  return false;
}

println('===============================================');
println('  Crypto Screener v60.2 - STARTER');
println('===============================================');
println('');
if (!existsSync(serverFile) || !existsSync(htmlFile)) {
  println('[ERROR] The folder is incomplete.');
  println(`Missing: ${!existsSync(serverFile) ? 'server.mjs ' : ''}${!existsSync(htmlFile) ? 'crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html' : ''}`);
  process.exit(2);
}
try {
  println(`[INFO] Node: ${process.version}`);
  const selected = await pickPort();
  if (!selected) {
    println(`[ERROR] No usable port found in ${BASE_PORT}-${MAX_PORT}.`);
    println('Close old Crypto Screener/Node windows and run start.bat again.');
    process.exit(3);
  }
  const url = `http://${HOST}:${selected.port}/?build=${encodeURIComponent(REQUIRED_VERSION)}&cb=${Date.now()}`;
  println(`[INFO] Port: ${selected.port}${selected.existing ? ' (existing v60 server)' : ''}`);
  if (!selected.existing) {
    println('[INFO] Starting local server...');
    spawnServer(selected.port);
    const ready = await waitForHealth(selected.port);
    if (!ready) {
      println('[ERROR] Server did not become ready within 30 seconds.');
      println(`        Expected: ${url}`);
      println(`        See: ${LOG}`);
      try {
        const tail = readFileSync(LOG, 'utf8').split(/\r?\n/).filter(Boolean).slice(-12);
        if (tail.length) { println(''); println('--- server_start.log ---'); tail.forEach(println); println('--- end log ---'); }
      } catch {}
      process.exit(4);
    }
  }
  println(`[OK] Crypto Screener is ready: ${url}`);
  println('[INFO] Opening the browser...');
  openBrowser(url);
  println('[OK] Done. You may close this starter window.');
} catch (e) {
  println(`[ERROR] ${e?.stack || e?.message || e}`);
  process.exit(5);
}
