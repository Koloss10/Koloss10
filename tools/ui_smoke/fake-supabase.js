/* Підставна база акаунтів для тестів інтерфейсу (замість vendor/supabase.js).
 * window.__FAKE_SB: 'in' — уже увійшли (типово), 'out' — не увійшли, '2fa' — увійшли паролем, потрібен код. */
(function (w) {
  const USER = { id: 'test-user', email: 'tester@example.com' };
  w.supabase = { createClient() {
    const mode = w.__FAKE_SB || 'in';
    const st = { session: mode === 'out' ? null : { user: USER }, aal: mode === '2fa' ? 'aal1' : 'aal2', subs: [] };
    const emit = (ev) => st.subs.forEach((cb) => cb(ev, st.session));
    const ok = (data) => Promise.resolve({ data, error: null });
    const err = (message) => Promise.resolve({ data: null, error: { message } });
    w.__fakeSbCalls = [];
    const log = (x) => w.__fakeSbCalls.push(x);
    return { auth: {
      getSession: () => ok({ session: st.session }),
      onAuthStateChange: (cb) => { st.subs.push(cb); return { data: { subscription: { unsubscribe() {} } } }; },
      signInWithPassword: ({ email, password }) => { log('signIn:' + email); if (password !== 'abcd1234') return err('Invalid login credentials'); st.session = { user: USER }; emit('SIGNED_IN'); return ok({ session: st.session }); },
      signOut: () => { log('signOut'); st.session = null; emit('SIGNED_OUT'); return ok({}); },
      signUp: () => ok({ session: null }), signInWithOtp: () => ok({}), verifyOtp: () => ok({}), resetPasswordForEmail: () => ok({}), updateUser: () => ok({}),
      mfa: {
        getAuthenticatorAssuranceLevel: () => ok({ currentLevel: st.aal, nextLevel: mode === '2fa' ? 'aal2' : st.aal }),
        listFactors: () => ok({ totp: mode === '2fa' || st.aal === 'aal2' && mode !== 'in' ? [{ id: 'f1', status: 'verified' }] : [] }),
        challengeAndVerify: ({ code }) => { log('totp:' + code); if (code !== '123456') return err('Invalid TOTP code entered'); st.aal = 'aal2'; emit('MFA_CHALLENGE_VERIFIED'); return ok({}); },
        enroll: () => ok({ id: 'f-new', totp: { qr_code: 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg"/>', secret: 'TESTSECRET' } }),
        unenroll: () => ok({}),
      } } };
  } };
})(window);
