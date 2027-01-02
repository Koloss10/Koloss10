/* Okavo Bridge — фандинг «монета + Short»: купити монету на споті й відкрити Short на таку саму кількість
 * на тій самій біржі. Ціна майже не важить, дохід дає фандинг. Лише показ і розрахунок, ордерів тут немає.
 * Працює і в браузері (window.OkavoCarry), і в Node для тестів (module.exports). */
(function (root) {
  'use strict';
  const DAY = 864e5, YEAR = 365;
  const COIN_SHARE = 0.7;          // 70 % суми в монеті, 30 % — запас під Short (як у перевірці на історії)
  const CORE = Object.freeze(['BTC', 'ETH']); // лише їх перевірено на історії
  const PERIODS = Object.freeze([30, 90, 365]);
  const DEFAULTS = Object.freeze({ amount: 1000, days: 90 });
  const MIN_VOLUME = 2e7, MAX_SPREAD = 0.2, OTHERS = 10, WINDOW_DAYS = 30;
  const TTL_OK = 30 * 60e3, TTL_FAIL = 5 * 60e3, PARALLEL = 3;

  const fin = (v) => (v === null || v === undefined || v === '' || !Number.isFinite(+v) ? null : +v);
  const quoteOk = (q) => !!q && fin(q.bid) > 0 && fin(q.ask) > 0 && +q.ask >= +q.bid;
  const mid = (q) => (+q.bid + +q.ask) / 2;
  const spreadPct = (q) => (q.ask - q.bid) / mid(q) * 100;

  // ставка у % за один інтервал → % на рік
  function annualRate(rate, intervalSec) {
    const r = fin(rate);
    return r === null ? null : r * (YEAR * 86400 / (intervalSec > 0 ? intervalSec : 28800));
  }
  // найбільший добовий обсяг ф'ючерса монети в доларах (Binance його тут не віддає, OKX дає в монетах)
  function coinVolume(venues) {
    return Math.max(0, ...Object.values(venues || {}).map((q) => (fin(q.volume) || 0) * (q.venueId === 'okx' ? fin(q.last) || 0 : 1)));
  }

  /* усі пари «спот + ф'ючерс» на одній біржі. feeOf(біржа, 'spot'|'futures') — % за одну угоду */
  function buildRows(data, feeOf) {
    const rows = [];
    for (const [sym, futs] of Object.entries((data && data.fut) || {})) {
      const volume = coinVolume(futs);
      for (const [venueId, fut] of Object.entries(futs)) {
        const spot = data.spot && data.spot[sym] && data.spot[sym][venueId];
        if (!quoteOk(spot) || !quoteOk(fut)) continue;
        const now = annualRate(fut.funding, fut.interval);
        if (now === null || Math.abs(mid(fut) / mid(spot) - 1) > 0.05) continue; // інша монета з тією ж назвою
        const spread = spreadPct(spot) + spreadPct(fut);
        const fee = 2 * (feeOf(venueId, 'spot') + feeOf(venueId, 'futures')); // відкриття й закриття обох частин
        rows.push({
          id: `${sym}:${venueId}`, sym, venueId, venue: fut.venue || venueId, marketSym: fut.marketSym, volume,
          now, spread, fee, cost: fee + spread, gap: (fut.bid / spot.ask - 1) * 100,
        });
      }
    }
    return rows;
  }

  /* скільки лишиться: annual — фандинг % на рік, cost — витрати % від розміру монети */
  function estimate({ annual, cost, amount, days }) {
    const coin = amount * COIN_SHARE;
    const perDay = coin * annual / 100 / YEAR, costUsd = coin * cost / 100;
    const income = perDay * days, net = income - costUsd;
    return { coin, income, costUsd, net, netAnnual: net / amount * YEAR / days * 100, paybackDays: perDay > 0 ? costUsd / perDay : null };
  }

  /* підсумок історії: list [{t, r}] — час у мс і ставка у % за інтервал */
  function historyStats(list, nowMs = Date.now()) {
    const x = (list || []).filter((e) => e && fin(e.t) !== null && fin(e.r) !== null && e.t > nowMs - WINDOW_DAYS * DAY && e.t <= nowMs + 60e3)
      .sort((a, b) => a.t - b.t).filter((e, i, a) => !i || e.t !== a[i - 1].t);
    if (x.length < 3 || nowMs - x[x.length - 1].t > 2 * DAY) return null;
    const days = (x[x.length - 1].t - x[0].t + (x[1].t - x[0].t)) / DAY;
    if (days < 1) return null;
    const byDay = new Map();
    x.forEach((e) => { const d = Math.floor((e.t - 1) / DAY); byDay.set(d, (byDay.get(d) || 0) + e.r); });
    const daily = [...byDay].map(([d, sum]) => ({ t: d * DAY, sum }));
    return { annual: x.reduce((s, e) => s + e.r, 0) / days * YEAR, days: Math.min(WINDOW_DAYS, Math.max(1, Math.round(days))), daily, negative: daily.filter((d) => d.sum < 0).length };
  }

  const HISTORY = Object.freeze({
    binance: { url: (m) => `https://fapi.binance.com/fapi/v1/fundingRate?symbol=${m}&limit=200`, list: (j) => j, map: (e) => ({ t: +e.fundingTime, r: e.fundingRate * 100 }) },
    bybit: { url: (m) => `https://api.bybit.com/v5/market/funding/history?category=linear&symbol=${m}&limit=200`, list: (j) => j.result && j.result.list, map: (e) => ({ t: +e.fundingRateTimestamp, r: e.fundingRate * 100 }) },
    okx: { url: (m) => `https://www.okx.com/api/v5/public/funding-rate-history?instId=${m}&limit=100`, list: (j) => j.data, map: (e) => ({ t: +e.fundingTime, r: (fin(e.realizedRate) ?? e.fundingRate) * 100 }) },
    bitget: { url: (m) => `https://api.bitget.com/api/v3/market/history-fund-rate?category=USDT-FUTURES&symbol=${m}&limit=100`, list: (j) => j.data && j.data.resultList, map: (e) => ({ t: +e.fundingRateTimestamp, r: e.fundingRate * 100 }) },
    gate: { url: (m) => `https://api.gateio.ws/api/v4/futures/usdt/funding_rate?contract=${m}&limit=100`, list: (j) => j, map: (e) => ({ t: e.t * 1000, r: e.r * 100 }) },
  });
  const historyUrl = (row) => HISTORY[row.venueId] ? HISTORY[row.venueId].url(encodeURIComponent(row.marketSym)) : null;
  function parseHistory(venueId, json) {
    const h = HISTORY[venueId], list = h && json ? h.list(json) : null;
    return Array.isArray(list) ? list.map(h.map) : [];
  }

  /* монети для екрана: BTC і ETH, далі інші ліквідні з найвищим фандингом зараз.
     stats: id → підсумок історії. У кожної монети найкраща біржа — перша. */
  function groupRows(rows, stats, { amount, days }) {
    const full = rows.map((r) => {
      const hist = (stats && stats[r.id]) || null;
      return { ...r, hist, est: estimate({ annual: hist ? hist.annual : r.now, cost: r.cost, amount, days }) };
    });
    const by = {};
    full.forEach((r) => { (by[r.sym] = by[r.sym] || []).push(r); });
    const order = (a, b) => (!!b.hist - !!a.hist) || b.est.net - a.est.net; // спершу ті, де є історія
    const core = CORE.filter((s) => by[s]).map((s) => by[s].sort(order));
    const others = Object.entries(by).filter(([s, v]) => !CORE.includes(s) && v[0].volume >= MIN_VOLUME)
      .map(([, v]) => v.filter((r) => r.now > 0 && r.spread <= MAX_SPREAD)).filter((v) => v.length)
      .sort((a, b) => Math.max(...b.map((r) => r.now)) - Math.max(...a.map((r) => r.now))).slice(0, OTHERS)
      .map((v) => v.sort(order)).sort((a, b) => order(a[0], b[0]));
    return { core, others };
  }
  // для яких рядків тягнути історію: BTC і ETH на всіх біржах, інші — лише там, де ставка найвища
  function historyTargets(groups) {
    return [...groups.core.flat(), ...groups.others.map((v) => v.reduce((a, b) => (b.now > a.now ? b : a)))];
  }

  const cache = new Map(); // id → {ts, stats}
  const fresh = (c, now) => !!c && now - c.ts < (c.stats ? TTL_OK : TTL_FAIL);
  async function loadHistory(rows, getJSON, onUpdate) {
    const queue = rows.filter((r) => historyUrl(r) && !fresh(cache.get(r.id), Date.now()));
    queue.forEach((r) => cache.set(r.id, { ts: Date.now(), stats: cache.get(r.id) ? cache.get(r.id).stats : null }));
    const worker = async () => {
      for (let r = queue.shift(); r; r = queue.shift()) {
        let stats = null;
        try { stats = historyStats(parseHistory(r.venueId, await getJSON(historyUrl(r), r.venueId))); }
        catch (e) { stats = null; } // біржа не відповіла: рядок лишається зі ставкою «зараз» і про це написано
        cache.set(r.id, { ts: Date.now(), stats });
        onUpdate();
      }
    };
    await Promise.all(Array.from({ length: PARALLEL }, worker));
  }
  const cachedStats = () => Object.fromEntries([...cache].map(([id, c]) => [id, c.stats]));

  /* ── екран ── */
  const nf = (v, d) => Math.abs(v).toLocaleString('uk-UA', { minimumFractionDigits: d, maximumFractionDigits: d });
  const signed = (v, d) => { const s = nf(v, d); return (/[1-9]/.test(s) ? (v > 0 ? '+' : '−') : '') + s; };
  const pct = (v, d = 1) => signed(v, d) + '\u00A0%';
  const usd = (v) => signed(v, 2) + ' $';
  const tone = (v) => (v > 0 ? 'ok-up' : v < 0 ? 'ok-dn' : 'ok-mu');
  const cleanAmount = (v) => { const n = fin(v); return n === null ? DEFAULTS.amount : Math.min(1e7, Math.max(10, n)); };

  function Bars({ React, hist }) {
    const e = React.createElement, max = Math.max(...hist.daily.map((d) => Math.abs(d.sum)), 1e-9);
    const plus = hist.daily.length - hist.negative;
    return e('div', { className: 'okc-hist' },
      e('div', { className: 'okc-bars', role: 'img', 'aria-label': `Фандинг за добу: ${plus} днів у плюсі, ${hist.negative} у мінусі` },
        hist.daily.map((d) => e('i', { key: d.t, title: new Date(d.t).toLocaleDateString('uk-UA') + ': ' + signed(d.sum, 3) + ' %' },
          e('u', { className: d.sum < 0 ? 'n' : '', style: { height: Math.max(2, Math.abs(d.sum) / max * 24) + 'px' } })))),
      e('small', null, `Фандинг щодня. Вгору: отримуєш (▲ ${plus}), вниз: платиш (▼ ${hist.negative}).`));
  }

  function Detail({ React, rows, amount, days }) {
    const e = React.createElement, r = rows[0], x = r.est;
    const line = (k, v, c) => e('div', { className: 'ok-kv', key: k }, e('span', null, k), e('b', { className: c || '' }, v));
    return e('div', { className: 'ok-detail' },
      r.hist && e(Bars, { React, hist: r.hist }),
      ...(r.hist ? [
        line(`Купити ${r.sym} на споті`, nf(x.coin, 0) + ' $'),
        line(`Short ${r.sym} на ф’ючерсі`, nf(x.coin, 0) + ' $'),
        line('Запас під Short', nf(amount - x.coin, 0) + ' $'),
        line(`Фандинг за ${days} днів`, usd(x.income), tone(x.income)),
        line('Комісії, 4 угоди', '−' + nf(x.coin * r.fee / 100, 2) + ' $'),
        line('Різниця купівлі й продажу', '−' + nf(x.coin * r.spread / 100, 2) + ' $'),
        line('Лишиться', usd(x.net), tone(x.net)),
        line('Витрати окупляться за', x.paybackDays === null ? 'не окупляться' : nf(Math.ceil(x.paybackDays), 0) + ' дн.'),
      ] : [line('Комісії й різниця цін, разом', '−' + nf(r.cost, 2) + '\u00A0%')]),
      line('Ф’ючерс відносно споту зараз', pct(r.gap, 2)),
      rows.length > 1 && e('div', { className: 'okc-venues' }, e('small', null, 'Фандинг на рік, без комісій'),
        e('table', null,
          e('thead', null, e('tr', null, ['Біржа', 'Зараз', 'У середньому'].map((h) => e('th', { key: h }, h)))),
          e('tbody', null, rows.map((v) => e('tr', { key: v.id }, e('td', null, v.venue), e('td', { className: tone(v.now) }, pct(v.now)),
            e('td', { className: v.hist ? tone(v.hist.annual) : 'ok-mu' }, v.hist ? pct(v.hist.annual) : '—')))))));
  }

  function Panel({ React, data, feeOf, getJSON, storage }) {
    const e = React.createElement;
    const [cfg, setCfg] = React.useState(() => {
      const s = storage.get() || {};
      return { amount: cleanAmount(s.amount), days: PERIODS.includes(s.days) ? s.days : DEFAULTS.days };
    });
    const [text, setText] = React.useState(String(cfg.amount));
    const [open, setOpen] = React.useState(null), [, redraw] = React.useState(0);
    const save = (p) => { const n = { ...cfg, ...p }; setCfg(n); storage.set(n); };
    const groups = groupRows(buildRows(data, feeOf), cachedStats(), cfg);
    const targets = historyTargets(groups), key = targets.map((r) => r.id).sort().join();
    React.useEffect(() => {
      let on = true;
      const go = () => loadHistory(targets, getJSON, () => on && redraw((n) => n + 1));
      go();
      const timer = setInterval(go, TTL_FAIL);
      return () => { on = false; clearInterval(timer); };
    }, [key]);

    const row = (rows) => {
      const r = rows[0], isOpen = open === r.sym, toggle = () => setOpen(isOpen ? null : r.sym);
      return e('article', { key: r.sym, className: 'ok-row' + (isOpen ? ' is-open' : '') },
        e('div', { className: 'ok-row-main', role: 'button', tabIndex: 0, 'aria-expanded': isOpen, onClick: toggle, onKeyDown: (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); toggle(); } } },
          e('div', { className: 'ok-hd' }, e('b', null, r.sym), e('span', { className: 'okc-venue' }, r.venue),
            e('strong', { className: r.hist ? tone(r.est.netAnnual) : 'ok-mu' }, r.hist ? pct(r.est.netAnnual) : '—'), e('small', null, r.hist ? 'на рік' : '')),
          r.hist && e('div', { className: 'okc-sum' }, e('span', null, `За ${cfg.days} днів після комісій`), e('b', null, usd(r.est.net))),
          e('div', { className: 'ok-note' }, r.hist ? `Сам фандинг: ${pct(r.hist.annual)} на рік у середньому за ${r.hist.days} дн., зараз ${pct(r.now)}`
            : `Ставка зараз: ${pct(r.now)} на рік. Історії ставок немає, тому результат не рахую`)),
        isOpen && e(Detail, { React, rows, ...cfg }));
    };
    return e('div', { className: 'okc' },
      e('p', { className: 'ok-hint' }, 'Купуєш монету й відкриваєш Short на таку саму суму на тій самій біржі. Рух ціни майже не важить, дохід дає фандинг. Це розрахунок, угод Bridge не відкриває.'),
      e('div', { className: 'okc-form' },
        e('label', null, 'Сума, $', e('input', { type: 'number', inputMode: 'decimal', min: 10, value: text, onChange: (ev) => { setText(ev.target.value); if (fin(ev.target.value) >= 10) save({ amount: cleanAmount(ev.target.value) }); }, onBlur: () => setText(String(cfg.amount)) })),
        e('div', { className: 'okc-seg', role: 'group', 'aria-label': 'Скільки тримати' }, PERIODS.map((d) => e('button', { key: d, type: 'button', 'aria-pressed': cfg.days === d, className: cfg.days === d ? 'on' : '', onClick: () => save({ days: d }) }, d === 365 ? 'рік' : d + ' днів')))),
      !groups.core.length && !groups.others.length
        ? e('p', { className: 'ok-hint' }, 'Чекаю на ціни й ставки бірж…')
        : e(React.Fragment, null,
          e('div', { className: 'ok-rows' }, groups.core.map(row)),
          groups.others.length > 0 && e('section', null, e('h2', { className: 'okc-h' }, 'Інші монети з високим фандингом'),
            e('p', { className: 'ok-hint' }, 'Обережно: на історії погоня за найвищою ставкою була збитковою. Ставка швидко падає, а комісії лишаються.'),
            e('div', { className: 'ok-rows' }, groups.others.map(row)))),
      e('details', { className: 'okc-risk' }, e('summary', null, 'Ризики й чого чекати'),
        e('ul', null,
          e('li', null, 'На історії 2022–2026 BTC і ETH разом дали близько +4 % на рік, у 2026 лише +1,7 %. Минуле не гарантує майбутнього.'),
          e('li', null, 'Фандинг буває від’ємним: тоді платиш ти.'),
          e('li', null, 'Якщо ціна різко виросте, Short можуть ліквідувати. Тому 30 % суми лишається запасом, і його треба поповнювати.'),
          e('li', null, 'Гроші лежать на біржі: її збій або блокування розрахунок не враховує.'),
          e('li', null, 'Різницю цін споту й ф’ючерса вважаємо незмінною. Комісії беруться з налаштувань Bridge.'))));
  }

  const CSS = `
.okc { max-width: 860px; font-variant-numeric: tabular-nums; }
.okc-mode { display: flex; gap: 6px; margin-bottom: 10px; }
.okc-mode button, .okc-seg button { min-height: 40px; padding: 0 12px; font-size: 13px; background: transparent; color: var(--csp-muted); border: 1px solid var(--csp-bdr); border-radius: 8px; cursor: pointer; }
.okc-mode button.on, .okc-seg button.on { color: var(--csp-text); border-color: var(--csp-acc); }
.okc-form { display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; margin-bottom: 6px; }
.okc-form label { font-size: 12px; color: var(--csp-muted); }
.okc-form input { display: block; width: 104px; height: 40px; margin-top: 4px; padding: 0 10px; font-size: 16px; box-sizing: border-box; color: var(--csp-text); background: var(--csp-bg); border: 1px solid var(--csp-bdr); border-radius: 8px; }
.okc-seg { display: flex; gap: 6px; }
.okc-venue { font-size: 12px; color: var(--csp-muted); }
.okc-sum { display: flex; justify-content: space-between; gap: 8px; margin-top: 6px; font-size: 13px; }
.okc-sum b, .okc .ok-kv b { font: 500 13px OkMono, monospace; white-space: nowrap; }
.okc .ok-kv { margin-top: 0; padding: 7px 4px; }
.look-simple .okc .ok-detail { padding: 4px 14px 12px; }
.okc-h { font-size: 15px; font-weight: 600; margin: 20px 0 4px; }
.okc-hist { padding: 4px 4px 8px; }
.okc-hist small, .okc-venues small { font-size: 11px; color: var(--csp-muted); }
.okc-bars { display: flex; gap: 2px; height: 50px; margin-bottom: 4px; background: linear-gradient(var(--csp-bdr), var(--csp-bdr)) center / 100% 1px no-repeat; }
.okc-bars i { flex: 1; position: relative; }
.okc-bars u { position: absolute; left: 0; right: 0; bottom: 50%; background: #4cc38a; }
.okc-bars u.n { bottom: auto; top: 50%; background: #f07584; }
.look-simple .okc-bars u { background: #14764a; } .look-simple .okc-bars u.n { background: #b8354a; }
.okc-venues { padding: 12px 4px 0; }
.okc-venues table { width: 100%; border-collapse: collapse; font-size: 13px; }
.okc-venues th { font-weight: 400; font-size: 11px; color: var(--csp-muted); }
.okc-venues th, .okc-venues td { text-align: right; padding: 5px 0; }
.okc-venues th:first-child, .okc-venues td:first-child { text-align: left; }
.okc-risk { margin: 18px 0; font-size: 12px; line-height: 1.5; color: var(--csp-muted); }
.okc-risk summary { cursor: pointer; padding: 8px 0; color: var(--csp-text); }
.okc-risk ul { margin: 0; padding-left: 18px; }
`;

  const api = { CORE, PERIODS, COIN_SHARE, annualRate, buildRows, estimate, historyStats, historyUrl, parseHistory, groupRows, historyTargets, Panel };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else {
    root.OkavoCarry = api;
    const s = root.document.createElement('style');
    s.id = 'okavo-carry-css';
    s.textContent = CSS;
    root.document.head.appendChild(s);
  }
})(typeof window !== 'undefined' ? window : globalThis);
