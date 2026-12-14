// Optional account sync through Supabase (Auth by emailed code or link, one JSON row per user).
// Off unless sync-config.js sets window.NBH_SUPABASE = {url, key} (the publishable key: public by design;
// row-level security in supabase/schema.sql keeps each person's row private). No library: plain fetch.
//
//   this device --merge--> learn_nice_state (user_id, data, updated_at) <--merge-- other devices
//
// The app gives init() two functions: get() -> {m, d, b, r} and set({m, d, b, r}).
//   m: place id -> {b: box 0-5, d: next due, t: last answered}; d: daily goal + counts;
//   b: bookmark {li, k, t}; r: time of the last "Reset progress" (older answers are dropped).
(function () {
  const C = window.NBH_SUPABASE || {};
  const URL_ = (C.url || '').replace(/\/+$/, ''), KEY = C.key || '';
  const AK = 'nicebyheart.auth', TABLE = 'learn_nice_state';
  const S = { configured: !!(URL_ && KEY), status: 'off', email: '', syncedAt: 0, message: '' };
  S.status = S.configured ? 'signed-out' : 'off';
  let auth = null, app = null, timer = 0, lastPull = 0, busy = null;
  const subs = new Set();
  const emit = () => subs.forEach(f => { try { f(S) } catch (e) {} });
  const setS = p => { Object.assign(S, p); emit() };
  try { auth = JSON.parse(localStorage.getItem(AK)) } catch (e) {}
  const saveAuth = () => { try { auth ? localStorage.setItem(AK, JSON.stringify(auth)) : localStorage.removeItem(AK) } catch (e) {} };

  // ---- merge (pure): the later answer wins per place; counts per day take the larger
  function merge(a, b) {
    a = a || {}; b = b || {};
    const r = Math.max(a.r || 0, b.r || 0), m = {};
    for (const src of [a.m || {}, b.m || {}]) for (const [k, v] of Object.entries(src)) {
      if (!v || (v.t || 0) < r) continue;
      const o = m[k];
      if (!o || (v.t || 0) > (o.t || 0) || ((v.t || 0) === (o.t || 0) && ((v.b || 0) > (o.b || 0) || ((v.b || 0) === (o.b || 0) && (v.d || 0) > (o.d || 0))))) m[k] = v;
    }
    const da = a.d || {}, db = b.d || {}, c = {};
    for (const src of [da.c || {}, db.c || {}]) for (const [k, n] of Object.entries(src)) c[k] = Math.max(c[k] || 0, n);
    const later = (da.gt || 0) >= (db.gt || 0) ? da : db;
    // quartier seals: kept from either device (earliest date); my places: the later edit wins
    const sl = {};
    for (const src of [da.s || {}, db.s || {}]) for (const [k, t] of Object.entries(src)) sl[k] = Math.min(sl[k] || t, t);
    const pl = (da.pt || 0) >= (db.pt || 0) ? da : db;
    const d = { goal: later.goal || da.goal || db.goal || 20, gt: later.gt || 0, c, s: sl, p: pl.p || [], pt: pl.pt || 0 };
    const ba = a.b, bb = b.b;
    const bm = !ba ? bb || null : !bb ? ba : ((ba.t || 0) >= (bb.t || 0) ? ba : bb);
    return { m, d, b: bm, r };
  }

  // ---- HTTP
  async function call(path, opt = {}, withUser = true) {
    const h = { apikey: KEY, 'Content-Type': 'application/json', ...(opt.headers || {}) };
    if (withUser) { await fresh(); if (!auth) throw new Error('Signed out'); h.Authorization = 'Bearer ' + auth.access_token }
    let res = await fetch(URL_ + path, { ...opt, headers: h });
    if (res.status === 401 && withUser && auth) { await refresh(); h.Authorization = 'Bearer ' + auth.access_token; res = await fetch(URL_ + path, { ...opt, headers: h }) }
    const txt = await res.text(); let j = null; try { j = txt ? JSON.parse(txt) : null } catch (e) {}
    if (!res.ok) throw new Error((j && (j.msg || j.message || j.error_description || j.error)) || ('HTTP ' + res.status));
    return j;
  }
  function takeSession(s) {
    if (!s || !s.access_token) throw new Error('No session');
    const uid = (s.user && s.user.id) || jwtSub(s.access_token);
    auth = { access_token: s.access_token, refresh_token: s.refresh_token, expires_at: s.expires_at ? s.expires_at * 1000 : Date.now() + (+s.expires_in || 3600) * 1000, uid, email: (s.user && s.user.email) || (auth && auth.email) || '' };
    saveAuth();
  }
  function jwtSub(t) { try { return JSON.parse(atob(t.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).sub } catch (e) { return '' } }
  async function refresh() {
    if (!auth || !auth.refresh_token) { signedOut(); throw new Error('Signed out') }
    try { takeSession(await call('/auth/v1/token?grant_type=refresh_token', { method: 'POST', body: JSON.stringify({ refresh_token: auth.refresh_token }) }, false)) }
    catch (e) { if (/invalid|not found|revoked|expired/i.test(e.message)) signedOut(); throw e }
  }
  async function fresh() { if (auth && auth.expires_at - Date.now() < 60e3) await refresh() }
  function signedOut() { auth = null; saveAuth(); setS({ status: 'signed-out', email: '' }) }

  // ---- sign in: emailed 6-digit code (works inside a Home Screen app) or the emailed link
  async function sendCode(email) {
    setS({ status: 'sending', message: '' });
    try {
      const back = location.href.replace(/[#?].*$/, '');
      await call('/auth/v1/otp?redirect_to=' + encodeURIComponent(back), { method: 'POST', body: JSON.stringify({ email, create_user: true }) }, false);
      setS({ status: 'code-sent', email });
    } catch (e) { setS({ status: 'signed-out', message: e.message }); throw e }
  }
  async function verify(email, code) {
    const s = await call('/auth/v1/verify', { method: 'POST', body: JSON.stringify({ type: 'email', email, token: String(code).replace(/\D/g, '') }) }, false);
    takeSession(s); setS({ email: auth.email || email }); await syncNow();
  }
  function fromLink() {
    const h = location.hash || '';
    if (!/access_token=|error_description=/.test(h)) return false;
    const p = new URLSearchParams(h.slice(1));
    history.replaceState(null, '', location.pathname + location.search);
    if (p.get('error_description')) { setS({ message: p.get('error_description').replace(/\+/g, ' ') }); return false }
    takeSession({ access_token: p.get('access_token'), refresh_token: p.get('refresh_token'), expires_in: p.get('expires_in'), expires_at: +p.get('expires_at') || 0 });
    return true;
  }
  async function signOut() {
    try { if (auth) await call('/auth/v1/logout', { method: 'POST' }) } catch (e) {}
    signedOut();
  }

  // ---- sync
  async function pull() {
    const rows = await call('/rest/v1/' + TABLE + '?select=data&user_id=eq.' + encodeURIComponent(auth.uid));
    return rows && rows[0] ? rows[0].data : null;
  }
  async function push(data) {
    await call('/rest/v1/' + TABLE + '?on_conflict=user_id', { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=minimal' }, body: JSON.stringify({ user_id: auth.uid, data, updated_at: new Date().toISOString() }) });
  }
  function syncNow() {
    if (!S.configured || !auth || !app) return Promise.resolve();
    if (busy) return busy;
    setS({ status: 'syncing', email: auth.email, message: '' });
    busy = (async () => {
      try {
        const remote = await pull();
        const merged = merge(app.get(), remote);
        app.set(merged);
        await push(merged);
        lastPull = Date.now();
        setS({ status: 'synced', syncedAt: Date.now() });
      } catch (e) { setS({ status: auth ? 'error' : 'signed-out', message: e.message }) }
      finally { busy = null }
    })();
    return busy;
  }
  // local change: push a few seconds later (pull first, so another device's answers are never overwritten)
  function changed() { if (!auth || !S.configured) return; clearTimeout(timer); timer = setTimeout(syncNow, 4000) }

  function init(a) {
    app = a;
    if (!S.configured) return;
    const linked = (() => { try { return fromLink() } catch (e) { setS({ message: e.message }); return false } })();
    if (auth) { setS({ status: 'synced', email: auth.email }); syncNow() } else if (!linked) setS({ status: 'signed-out' });
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && auth && Date.now() - lastPull > 60e3) syncNow() });
    window.addEventListener('pagehide', () => { if (timer) { clearTimeout(timer); timer = 0; syncNow() } });
  }

  window.NBHSync = { init, changed, syncNow, sendCode, verify, signOut, merge, state: () => S, onChange: f => { subs.add(f); return () => subs.delete(f) } };
})();
