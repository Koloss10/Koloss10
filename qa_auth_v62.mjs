// Okavo Bridge v62: вхід в акаунт Okavo — модуль app/okavo-auth.js на підставній базі,
// підключення на сторінці, правила безпеки сторінки (CSP) і роздача файлів сервером.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import os from 'node:os';
import { buildPolicy } from './tools/csp.mjs';

const require = createRequire(import.meta.url);
const A = require('./app/okavo-auth.js');
const html = fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8');
const authSrc = fs.readFileSync('app/okavo-auth.js', 'utf8');
let n = 0; const fails = [];
const ok = (c, m) => { n++; if (!c) fails.push(m); };

// ---------- підставна база: записує виклики, відповідає як supabase-js ----------
function fakeClient({ session = null, aal = { currentLevel: 'aal1', nextLevel: 'aal1' }, factors = [], errors = {} } = {}) {
  const calls = []; const subs = [];
  const res = (name, data) => { calls.push(name); return errors[name] ? { data: null, error: { message: errors[name] } } : { data, error: null }; };
  return {
    calls, subs,
    auth: {
      getSession: async () => res('getSession', { session }),
      signInWithPassword: async (a) => res('signInWithPassword:' + a.email, { session: {} }),
      signUp: async (a) => res('signUp:' + a.email, { session: errors.noSession ? null : {} }),
      signInWithOtp: async (a) => res('signInWithOtp:' + a.options.shouldCreateUser, {}),
      verifyOtp: async (a) => res('verifyOtp:' + a.type, {}),
      resetPasswordForEmail: async (e, o) => res('reset:' + o.redirectTo, {}),
      updateUser: async () => res('updateUser', {}),
      signOut: async () => res('signOut', {}),
      onAuthStateChange: (cb) => { subs.push(cb); return { data: { subscription: { unsubscribe: () => calls.push('unsubscribe') } } }; },
      mfa: {
        getAuthenticatorAssuranceLevel: async () => res('aal', aal),
        listFactors: async () => res('listFactors', { totp: factors }),
        challengeAndVerify: async (a) => res('verify:' + a.factorId + ':' + a.code, {}),
        enroll: async () => res('enroll', { id: 'f-new', totp: { qr_code: 'data:image/svg+xml;utf8,<svg/>', secret: 'ABC' } }),
        unenroll: async (a) => res('unenroll:' + a.factorId, {}),
      },
    },
  };
}
const REDIRECT = 'http://127.0.0.1:8787/';

// A. правила й повідомлення
ok(A.pwOk('abcd1234') && !A.pwOk('abcdefgh') && !A.pwOk('12345678') && !A.pwOk('ab12'), 'password rule: 8+ chars, letters and digits');
ok(A.emailOk('a@b.co') && !A.emailOk('ab.co') && !A.emailOk(' '), 'email check');
ok(A.authMsg({ message: 'Invalid login credentials' }).startsWith('Невірний email або пароль'), 'wrong password message is Ukrainian');
ok(A.authMsg({ message: 'Password should contain at least one letter' }) === A.PWRULE, 'weak password maps to the rule');
ok(/зачекайте хвилину/.test(A.authMsg({ message: 'Request rate limit reached' })), 'rate limit message');
ok(/Немає з’єднання/.test(A.authMsg(new TypeError('Failed to fetch'))), 'network error message');
ok(A.emMask('andrew@mail.com') === 'and…@mail.com' && A.emMask('ab@x.io') === 'ab@x.io', 'email is masked');

// B. вхід, реєстрація, лист, пароль
{
  const c = fakeClient(), a = A.create(c, REDIRECT);
  ok((await a.signIn('bad', 'abcd1234')).ok === false && !c.calls.length, 'invalid email is refused before calling the base');
  ok((await a.signIn(' u@x.io ', 'abcd1234')).ok && c.calls.includes('signInWithPassword:u@x.io'), 'sign in trims email');
  ok((await a.signUp('u@x.io', 'short')).ok === false, 'sign up enforces the password rule');
  ok((await a.sendCode('u@x.io')).ok && c.calls.includes('signInWithOtp:false'), 'email code never creates a new account');
  ok((await a.resetPassword('u@x.io')).ok && c.calls.includes('reset:' + REDIRECT), 'reset link returns to this page');
  ok((await a.setPassword('abcd1234', 'abcd1235')).error === 'Паролі не збігаються.', 'password repeat must match');
  const off = a.onChange(() => {}); off();
  ok(c.calls.includes('unsubscribe'), 'auth listener can be removed');
}
{
  const c = fakeClient({ errors: { noSession: true } }), a = A.create(c, REDIRECT);
  const r = await a.signUp('u@x.io', 'abcd1234');
  ok(r.ok && r.data.needConfirm === true, 'sign up without session asks to confirm email');
}
{
  const c = fakeClient({ errors: { 'signInWithPassword:u@x.io': 'Invalid login credentials' } }), a = A.create(c, REDIRECT);
  const r = await a.signIn('u@x.io', 'abcd1234');
  ok(!r.ok && r.error.startsWith('Невірний email'), 'base error comes back as a readable message');
}

// C. стан і двофакторний вхід
{
  ok((await A.create(fakeClient(), REDIRECT).state()).data.user === null, 'no session means signed out');
  const user = { id: 'u1', email: 'u@x.io' };
  const plain = await A.create(fakeClient({ session: { user } }), REDIRECT).state();
  ok(plain.data.user.id === 'u1' && plain.data.needCode === false, 'signed in without 2FA opens the app');
  const c = fakeClient({ session: { user }, aal: { currentLevel: 'aal1', nextLevel: 'aal2' }, factors: [{ id: 'f1', status: 'verified' }] });
  const a = A.create(c, REDIRECT), st = await a.state();
  ok(st.data.needCode === true && st.data.factorId === 'f1', 'password alone is not enough when 2FA is on');
  ok((await a.verifyTotp('f1', '12 34')).ok === false && !c.calls.some((x) => x.startsWith('verify:')), '2FA code must be 6 digits');
  ok((await a.verifyTotp('f1', '123 456')).ok && c.calls.includes('verify:f1:123456'), '2FA code is verified against the factor');
  const done = await A.create(fakeClient({ session: { user }, aal: { currentLevel: 'aal2', nextLevel: 'aal2' }, factors: [{ id: 'f1', status: 'verified' }] }), REDIRECT).state();
  ok(done.data.needCode === false, 'after the code the app opens');
}
{
  const c = fakeClient({ factors: [{ id: 'old', status: 'unverified' }, { id: 'keep', status: 'verified' }] }), a = A.create(c, REDIRECT);
  const r = await a.totpEnroll();
  ok(r.ok && r.data.factorId === 'f-new' && r.data.qr.startsWith('data:image/svg'), 'enroll returns a QR code');
  ok(c.calls.includes('unenroll:old') && !c.calls.includes('unenroll:keep'), 'enroll clears only unfinished factors');
}
{
  const a = A.create(null, REDIRECT);
  ok(a.available === false && (await a.signIn('u@x.io', 'abcd1234')).ok === false && (await a.state()).ok === false, 'no library means no way in');
}

// D. ключ і адреса бази: лише публічний ключ і лише база Okavo Pilot
{
  const keys = authSrc.match(/eyJ[\w-]+\.[\w-]+\.[\w-]+/g) || [];
  ok(keys.length === 1, 'exactly one key in the auth module');
  const payload = JSON.parse(Buffer.from(keys[0].split('.')[1], 'base64url').toString());
  ok(payload.role === 'anon' && payload.ref === 'krmnaypaitruhqgaxkfw', 'the key is the public anon key of the Okavo base');
  const pilotKey = /SBKEY='([^']+)'/.exec(fs.existsSync('/home/user/orbix/src/js/account/18-cloud-auth-security.js') ? fs.readFileSync('/home/user/orbix/src/js/account/18-cloud-auth-security.js', 'utf8') : '');
  if (pilotKey) ok(pilotKey[1] === keys[0], 'same key as Okavo Pilot');
  const all = [html, fs.readFileSync('server.mjs', 'utf8')].join('');
  ok(!/service_role/.test(all + authSrc) && !(all.match(/eyJ[\w-]+\.[\w-]+\.[\w-]+/g) || []).length, 'no keys in the page or the server');
}

// E. сторінка: вхід перед застосунком, бібліотеки по порядку, CSP
{
  ok(html.includes("render(ce(AppErrorBoundary,null,ce(OkavoAuthGate,null,ce(App))))"), 'the app renders only inside the login gate');
  const iSb = html.indexOf('<script src="vendor/supabase.js"></script>'), iAuth = html.indexOf('<script src="app/okavo-auth.js"></script>'), iInline = html.indexOf('<script>');
  ok(iSb > 0 && iSb < iAuth && iAuth < iInline, 'supabase.js, then okavo-auth.js, then the app');
  ok(crypto.createHash('sha256').update(fs.readFileSync('vendor/supabase.js')).digest('hex') === '8596965fe918e656600a1b568d3a168f5c0d3d22a600886bb6f44a6555db01e7', 'vendor/supabase.js is the official 2.45.4 build');
  const policy = buildPolicy(html), connect = (policy.match(/connect-src ([^;]+)/) || [])[1] || '';
  ok(connect.includes('https://krmnaypaitruhqgaxkfw.supabase.co'), 'CSP lets the page reach the Okavo base');
  ok(connect.includes('https://discord.com'), 'CSP lets Discord alerts through');
  ok(!/connect-src[^;]*\*\.supabase\.co/.test(policy) && !/connect-src[^;]*https:(\s|;)/.test(policy), 'CSP names the base exactly, no wildcard');
  ok(/script-src 'self' 'sha256-/.test(policy), 'scripts still only from the app itself');
  ok(!/Crypto Screener(?! PRO\))/.test(html.replace(/CryptoScreenerLogo/g, '')), 'no old product name left in the page');
  ok(html.includes('<title>Okavo Bridge — арбітражний скрінер</title>'), 'page title is Okavo Bridge');
  ok(html.includes("onLogout:()=>{if(window.OkavoAuth)window.OkavoAuth.signOut();}"), 'sidebar logout signs out of the Okavo account');
}

// F. сервер віддає лише дозволені файли
{
  const PORT = 8900 + Math.floor(Math.random() * 90), B = `http://127.0.0.1:${PORT}`, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'csa-'));
  const proc = spawn('node', ['server.mjs'], { env: { ...process.env, PORT: String(PORT), CS_STATE_DIR: dir }, stdio: 'ignore' });
  try {
    for (let i = 0; i < 50; i++) { try { if ((await fetch(B + '/api/health')).ok) break; } catch (_) {} await new Promise((r) => setTimeout(r, 100)); }
    const auth = await fetch(B + '/app/okavo-auth.js');
    ok(auth.status === 200 && /javascript/.test(auth.headers.get('content-type')) && (await auth.text()) === authSrc, 'server serves app/okavo-auth.js');
    ok((await fetch(B + '/vendor/supabase.js')).status === 200, 'server serves vendor/supabase.js');
    for (const p of ['/app/../server.mjs', '/app/%2e%2e/server.mjs', '/app/secret.js', '/app/okavo-auth.js/', '/vendor/okavo-auth.js', '/app/react.production.min.js'])
      ok((await fetch(B + p)).status === 404, 'server refuses ' + p);
  } finally { proc.kill(); }
}

if (fails.length) { console.log(fails.map((f) => 'FAIL ' + f).join('\n')); process.exit(1); }
console.log(`auth/csp/server: ${n} checks PASS`);
