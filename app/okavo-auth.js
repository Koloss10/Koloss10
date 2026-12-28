/* Okavo Bridge — вхід в акаунт Okavo (та сама база, що в Okavo Pilot).
 * Працює і в браузері (window.OkavoAuth), і в Node для тестів (module.exports).
 * Адреса й публічний ключ бази не секретні: доступ до даних обмежують правила бази (RLS). */
(function (root) {
  'use strict';
  const SB_URL = 'https://krmnaypaitruhqgaxkfw.supabase.co';
  const SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImtybW5heXBhaXRydWhxZ2F4a2Z3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ3NzgwMjIsImV4cCI6MjExMDM1NDAyMn0.g91ptIoKGGXaTiz49Y1ukSFDX-709Vf8LbpuxYzapZU';
  const CODE_LEN = 6;

  // правило пароля — так само налаштоване в базі (Authentication → Email)
  const PWRULE = 'Пароль: щонайменше 8 символів, латинські літери й цифри.';
  const BETA_NOMAIL = 'Листи з кодом і посиланням під час бета-тесту не надсилаються. Увійдіть паролем. Якщо забули пароль — напишіть власнику платформи й вкажіть свою пошту.';
  const MESSAGES = Object.freeze({
    'Invalid login credentials': 'Невірний email або пароль. Якщо акаунта з цією поштою ще немає — натисніть «Зареєструватися».',
    'Email not confirmed': 'Спершу підтвердіть адресу за посиланням у листі.',
    'User already registered': 'Такий акаунт уже є — просто увійдіть.',
    'Token has expired or is invalid': 'Код неправильний або застарів.',
    'Invalid TOTP code entered': 'Неправильний код з Google Authenticator.',
    'New password should be different from the old password.': 'Новий пароль має відрізнятися від старого.',
    'Signups not allowed for otp': 'Акаунта з такою поштою немає — спершу зареєструйтесь.',
    'Email address not authorized': BETA_NOMAIL,
  });
  const PATTERNS = [
    [/Password should (contain|be at least)|weak.?password/i, PWRULE],
    [/email address not authorized|email_address_not_authorized/i, BETA_NOMAIL],
    [/email rate limit exceeded|over_email_send_rate_limit/i, 'Ліміт листів вичерпано — увійдіть паролем.'],
    [/rate limit|too many|only request this after/i, 'Забагато спроб поспіль — зачекайте хвилину й спробуйте ще раз.'],
    [/duplicate key|Database error saving new user/i, 'Запит уже надіслано. Перевірте пошту: там лист для підтвердження.'],
    [/invalid.*(code|totp)|expired/i, 'Код неправильний або застарів.'],
    [/Failed to fetch|NetworkError|Load failed|fetch failed/i, 'Немає з’єднання з акаунтом Okavo. Перевірте інтернет і спробуйте ще раз.'],
  ];

  const pwOk = (p) => String(p).length >= 8 && /[A-Za-z]/.test(p) && /\d/.test(p);
  const emailOk = (e) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(e || '').trim());
  const digits = (c) => String(c || '').replace(/\D/g, '');
  const authMsg = (e) => {
    const m = (e && e.message) || String(e || '');
    if (MESSAGES[m]) return MESSAGES[m];
    const hit = PATTERNS.find(([re]) => re.test(m));
    return hit ? hit[1] : m;
  };
  const emMask = (e) => {
    const [a, d] = String(e || '').split('@');
    return d ? (a.length <= 3 ? a : a.slice(0, 3) + '…') + '@' + d : String(e || '');
  };
  const ok = (data) => ({ ok: true, data: data ?? null, error: '' });
  const fail = (msg) => ({ ok: false, data: null, error: msg });
  const fromResult = (r, pick) => (r && r.error ? fail(authMsg(r.error)) : ok(pick ? pick(r && r.data) : r && r.data));

  function create(client, redirectUrl) {
    const sb = client || null;
    const redirect = () => (typeof redirectUrl === 'function' ? redirectUrl() : redirectUrl) || undefined;
    const guard = async (fn) => {
      if (!sb) return fail('Немає з’єднання з акаунтом Okavo. Перевірте інтернет і перезавантажте сторінку.');
      try { return await fn(); } catch (e) { return fail(authMsg(e)); }
    };

    const verifiedTotp = async () => {
      const f = await sb.auth.mfa.listFactors();
      if (f.error) throw f.error;
      return ((f.data && f.data.totp) || []).find((x) => x.status === 'verified') || null;
    };

    return Object.freeze({
      available: !!sb,
      /** поточний користувач і чи потрібен ще код 2FA */
      state: () => guard(async () => {
        const s = await sb.auth.getSession();
        if (s.error) throw s.error;
        const user = s.data && s.data.session && s.data.session.user;
        if (!user) return ok({ user: null, needCode: false, factorId: null });
        const a = await sb.auth.mfa.getAuthenticatorAssuranceLevel();
        const needCode = !!(a.data && a.data.nextLevel === 'aal2' && a.data.currentLevel !== 'aal2');
        const factor = needCode ? await verifiedTotp() : null;
        return ok({ user, needCode: needCode && !!factor, factorId: factor ? factor.id : null });
      }),
      signIn: (email, password) => guard(async () => {
        const e = String(email || '').trim();
        if (!emailOk(e) || String(password || '').length < 6) return fail('Вкажіть email і пароль.');
        return fromResult(await sb.auth.signInWithPassword({ email: e, password }));
      }),
      signUp: (email, password) => guard(async () => {
        const e = String(email || '').trim();
        if (!emailOk(e) || !pwOk(password)) return fail('Вкажіть email і пароль: від 8 символів, латинські літери й цифри.');
        const r = await sb.auth.signUp({ email: e, password, options: { emailRedirectTo: redirect() } });
        if (r.error) return fail(authMsg(r.error));
        // пошта вже зареєстрована: база повертає користувача без жодного способу входу (identities: [])
        const ids = r.data && r.data.user && r.data.user.identities;
        if (Array.isArray(ids) && ids.length === 0) return fail(MESSAGES['User already registered']);
        return ok({ needConfirm: !(r.data && r.data.session) });
      }),
      sendCode: (email) => guard(async () => {
        const e = String(email || '').trim();
        if (!emailOk(e)) return fail('Вкажіть email, на який зареєстровано акаунт.');
        return fromResult(await sb.auth.signInWithOtp({ email: e, options: { shouldCreateUser: false, emailRedirectTo: redirect() } }));
      }),
      verifyEmailCode: (email, code) => guard(async () => {
        const e = String(email || '').trim(), t = String(code || '').replace(/\s/g, '');
        if (!emailOk(e) || !t) return fail('Вкажіть email і код з листа.');
        return fromResult(await sb.auth.verifyOtp({ email: e, token: t, type: 'email' }));
      }),
      resetPassword: (email) => guard(async () => {
        const e = String(email || '').trim();
        if (!emailOk(e)) return fail('Вкажіть email, на який зареєстровано акаунт.');
        return fromResult(await sb.auth.resetPasswordForEmail(e, { redirectTo: redirect() }));
      }),
      setPassword: (password, repeat) => guard(async () => {
        if (!pwOk(password)) return fail(PWRULE);
        if (password !== repeat) return fail('Паролі не збігаються.');
        return fromResult(await sb.auth.updateUser({ password }));
      }),
      /** другий крок входу: 6 цифр з Google Authenticator */
      verifyTotp: (factorId, code) => guard(async () => {
        const c = digits(code);
        if (c.length !== CODE_LEN) return fail('Введіть 6 цифр.');
        if (!factorId) return fail('Двофакторний вхід не знайдено. Увійдіть ще раз.');
        return fromResult(await sb.auth.mfa.challengeAndVerify({ factorId, code: c }));
      }),
      totpStatus: () => guard(async () => ok({ factor: await verifiedTotp() })),
      /** увімкнення 2FA: спершу QR-код, потім підтвердження кодом */
      totpEnroll: () => guard(async () => {
        const f = await sb.auth.mfa.listFactors();
        if (f.error) throw f.error;
        for (const x of ((f.data && f.data.totp) || []).filter((y) => y.status !== 'verified')) await sb.auth.mfa.unenroll({ factorId: x.id });
        const r = await sb.auth.mfa.enroll({ factorType: 'totp', friendlyName: 'Okavo ' + Date.now() });
        return fromResult(r, (d) => ({ factorId: d.id, qr: d.totp && d.totp.qr_code, secret: d.totp && d.totp.secret }));
      }),
      totpConfirm: (factorId, code) => guard(async () => {
        const c = digits(code);
        if (c.length !== CODE_LEN) return fail('Введіть 6 цифр.');
        return fromResult(await sb.auth.mfa.challengeAndVerify({ factorId, code: c }));
      }),
      totpDisable: (factorId) => guard(async () => fromResult(await sb.auth.mfa.unenroll({ factorId }))),
      signOut: () => guard(async () => fromResult(await sb.auth.signOut())),
      /** події входу/виходу; повертає функцію відписки */
      onChange: (cb) => {
        if (!sb) return () => {};
        const r = sb.auth.onAuthStateChange((event, session) => cb(event, session));
        const sub = r && r.data && r.data.subscription;
        return () => { if (sub) sub.unsubscribe(); };
      },
    });
  }

  function browserClient() {
    try {
      const lib = root.supabase;
      return lib && lib.createClient ? lib.createClient(SB_URL, SB_KEY, { auth: { storageKey: 'okavo-bridge-auth' } }) : null;
    } catch (e) {
      return null;
    }
  }

  const api = { SB_URL, PWRULE, BETA_NOMAIL, pwOk, emailOk, authMsg, emMask, create, browserClient };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.OkavoAuth = Object.freeze({ ...api, ...create(browserClient(), () => root.location.origin + root.location.pathname) });
})(typeof globalThis !== 'undefined' ? globalThis : this);
