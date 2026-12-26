// Екран входу Okavo Bridge у jsdom: справжня сторінка й сервер, підставна база акаунтів (fake-supabase.js).
// Перевіряє: без входу застосунок не відкривається; неправильний пароль і код відхиляються; правильні — відкривають; вихід повертає на вхід.
import { JSDOM, ResourceLoader, VirtualConsole } from 'jsdom'; import { fileURLToPath } from 'node:url'; import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../..');
const PORT = 8700 + Math.floor(Math.random() * 90), B = `http://127.0.0.1:${PORT}`;
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'csauth-'));
const srv = spawn('node', ['server.mjs'], { cwd: ROOT, env: { ...process.env, PORT: String(PORT), CS_STATE_DIR: dir }, stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
for (let i = 0; i < 60; i++) { try { if ((await fetch(B + '/api/health')).ok) break; } catch (_) {} await sleep(100); }
const NM = path.join(HERE, 'node_modules');
const LOCAL = { 'react.production.min.js': NM + '/react/umd/react.production.min.js', 'react-dom.production.min.js': NM + '/react-dom/umd/react-dom.production.min.js', 'chart.umd.js': NM + '/chart.js/dist/chart.umd.js', 'vendor/supabase.js': path.join(HERE, 'fake-supabase.js') };
class RL extends ResourceLoader { fetch(url, o) { const k = Object.keys(LOCAL).find((x) => url.endsWith(x)); if (k) return Promise.resolve(fs.readFileSync(LOCAL[k])); return super.fetch(url, o); } }
const fails = []; let n = 0; const ok = (c, m) => { n++; if (!c) fails.push(m); };

async function open(mode) {
  const errors = []; const vc = new VirtualConsole(); vc.on('jsdomError', (e) => errors.push(String(e.message || e).slice(0, 160)));
  const dom = await JSDOM.fromURL(B + '/', { runScripts: 'dangerously', resources: new RL(), pretendToBeVisual: true, virtualConsole: vc, beforeParse(w) {
    w.__FAKE_SB = mode;
    w.fetch = (u, o) => (String(u).startsWith(B) || String(u).startsWith('/') ? fetch(new URL(String(u), B), o) : Promise.reject(new Error('offline in test')));
    w.WebSocket = class { constructor() { setTimeout(() => this.onerror && this.onerror(new Error('off')), 30); } send() {} close() {} addEventListener() {} removeEventListener() {} };
    w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
    w.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} }; w.IntersectionObserver = w.ResizeObserver;
    w.HTMLCanvasElement.prototype.getContext = function () { return new Proxy({ canvas: this, measureText: () => ({ width: 10 }), createLinearGradient: () => ({ addColorStop() {} }), getImageData: () => ({ data: [] }) }, { get: (t, k) => (k in t ? t[k] : () => {}), set: () => true }); };
    w.scrollTo = () => {};
  } });
  await sleep(1200);
  return { w: dom.window, doc: dom.window.document, errors, close: () => dom.window.close() };
}
const type = (w, el, v) => { const set = Object.getOwnPropertyDescriptor(w.HTMLInputElement.prototype, 'value').set; set.call(el, v); el.dispatchEvent(new w.Event('input', { bubbles: true })); };
const click = (w, el) => el.dispatchEvent(new w.MouseEvent('click', { bubbles: true }));
const btn = (doc, label) => [...doc.querySelectorAll('button')].find((b) => b.textContent.trim() === label);
const appShown = (doc) => !!doc.querySelector('.csp-side-rail, .csp-splash, .csp-splash-card');
const status = (doc) => (doc.querySelector('[role=status]') || {}).textContent || '';

try {
  // 1. не увійшли: лише екран входу
  let p = await open('out');
  ok(p.doc.title === 'Okavo Bridge — арбітражний скрінер', 'title is Okavo Bridge');
  ok(!!p.doc.querySelector('#okavo-email') && !!p.doc.querySelector('#okavo-password'), 'login form is shown');
  ok(!appShown(p.doc), 'app is hidden before sign in');
  type(p.w, p.doc.querySelector('#okavo-email'), 'tester@example.com');
  type(p.w, p.doc.querySelector('#okavo-password'), 'wrong999');
  click(p.w, btn(p.doc, 'Увійти')); await sleep(400);
  ok(/Невірний email або пароль/.test(status(p.doc)) && !appShown(p.doc), 'wrong password is refused');
  type(p.w, p.doc.querySelector('#okavo-password'), 'abcd1234');
  click(p.w, btn(p.doc, 'Увійти')); await sleep(800);
  ok(appShown(p.doc) && !p.doc.querySelector('#okavo-email'), 'right password opens the app');
  await p.w.OkavoAuth.signOut(); await sleep(500);
  ok(!!p.doc.querySelector('#okavo-email') && !appShown(p.doc), 'sign out returns to the login screen');
  ok(!p.errors.length, 'no page errors (signed out): ' + p.errors.join(' | '));
  p.close();

  // 2. увімкнено 2FA: після пароля потрібен код
  p = await open('2fa');
  ok(!!p.doc.querySelector('#okavo-totp') && !appShown(p.doc), '2FA code screen before the app');
  type(p.w, p.doc.querySelector('#okavo-totp'), '111111'); click(p.w, btn(p.doc, 'Підтвердити')); await sleep(400);
  ok(/Неправильний код/.test(status(p.doc)) && !appShown(p.doc), 'wrong 2FA code is refused');
  type(p.w, p.doc.querySelector('#okavo-totp'), '123456'); click(p.w, btn(p.doc, 'Підтвердити')); await sleep(800);
  ok(appShown(p.doc), 'right 2FA code opens the app');
  ok(p.w.__fakeSbCalls.includes('totp:123456'), 'code went to the base');
  p.close();

  // 3. уже увійшли: застосунок одразу; Безпека показує акаунт Okavo
  p = await open('in');
  ok(appShown(p.doc) && !p.doc.querySelector('#okavo-email'), 'signed-in user goes straight to the app');
  await sleep(2200);
  const prof = p.doc.querySelector('[title="Профіль / Налаштування"]'); if (prof) click(p.w, prof); await sleep(600);
  const sec = [...p.doc.querySelectorAll('button,div,span')].find((e) => e.textContent.trim() === '🔒 Безпека' || e.textContent.trim() === 'Безпека'); if (sec) click(p.w, sec); await sleep(800);
  const txt = p.doc.body.textContent;
  ok(/Акаунт Okavo/.test(txt) && /tes…@example\.com/.test(txt), 'Security shows the Okavo account with masked email');
  ok(/Двофакторний вхід/.test(txt) && !!btn(p.doc, 'Увімкнути'), 'Security offers to turn on 2FA');
  click(p.w, btn(p.doc, 'Увімкнути')); await sleep(500);
  ok(!!p.doc.querySelector('img[alt="QR-код для Google Authenticator"]') && /TESTSECRET/.test(p.doc.body.textContent), '2FA setup shows QR code and key');
  ok(!p.errors.length, 'no page errors (signed in): ' + p.errors.join(' | '));
  p.close();
} finally { srv.kill(); }

if (fails.length) { console.log(fails.map((f) => 'FAIL ' + f).join('\n')); process.exit(1); }
console.log(`AUTH SMOKE: PASS (${n} checks)`);
