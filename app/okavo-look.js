/* Okavo Bridge — вигляди інтерфейсу: «Міст», «Чистий», «Простою мовою» і старий з темами.
 * Лише оформлення: цін, комісій і розрахунків бота цей файл не змінює.
 * Працює і в браузері (window.OkavoLook), і в Node для тестів (module.exports).
 * Значки — Lucide (ISC). */
(function (root) {
  'use strict';
  const LOOKS = Object.freeze([
    { id: 'mist', name: 'Міст', desc: 'Темний. Рядки з «мостом» між двома біржами.' },
    { id: 'clean', name: 'Чистий', desc: 'Звична таблиця без емодзі, переливів і зайвих рамок.' },
    { id: 'simple', name: 'Простою мовою', desc: 'Світлий. Різницю показано в доларах з 1000 $.' },
    { id: 'classic', name: 'Старий', desc: 'Як було раніше, з усіма 15 темами.' },
  ]);
  const DEFAULT_LOOK = 'mist';
  const normalizeLook = (v) => (LOOKS.some((l) => l.id === v) ? v : DEFAULT_LOOK);

  const common = { warn: '#d9a13b', radius: 5, shadow: 'none', density: 'balanced', nav: 'underline', minFs: 12, buttonRadius: 8, icons: [''] };
  const dark = { bg: '#141415', card: '#19191b', card2: '#1f1f22', top: '#141415', text: '#ededed', mt: '#8b8b92', bdr: '#29292c', str: 'rgba(255,255,255,0.012)', pos: '#4cc38a', neg: '#f07584', grid: '#222225', hover: '#1f1f22' };
  const plex = "OkPlex, system-ui, sans-serif";
  const PALETTES = Object.freeze({
    mist: { ...common, ...dark, n: 'Міст', acc: '#e2a94f', acc2: '#e2a94f', onAcc: '#1a1206', uiFont: plex },
    clean: { ...common, ...dark, n: 'Чистий', acc: '#4f8ef5', acc2: '#4f8ef5', onAcc: '#08101f', uiFont: plex },
    simple: { ...common, n: 'Простою мовою', bg: '#fbfbfa', card: '#ffffff', card2: '#f3f3f1', top: '#fbfbfa', text: '#181816', mt: '#66665f', bdr: '#e3e3df', acc: '#1f6f5f', acc2: '#1f6f5f', onAcc: '#ffffff', str: 'rgba(0,0,0,0.018)', pos: '#14764a', neg: '#b8354a', grid: '#e8e8e4', hover: '#f3f3f1', uiFont: "OkGolos, system-ui, sans-serif" },
  });

  /* ── емодзі: прибираємо з написів; самотній значок замінюємо лінійним ── */
  const EMOJI = /(?![\u2190-\u21FF\u00A9\u00AE\u2122\u2713\u2715\u2716\u2605\u2606\u25B6\u25C0])[\p{Extended_Pictographic}]\uFE0F?(\u200D\p{Extended_Pictographic}\uFE0F?)*[ \u00A0]?/gu;
  const ICON_FOR = { '📌': 'pin', '🤖': 'bot', '👤': 'user', '🔔': 'bell', '🔒': 'lock', '⚙️': 'settings', '⚙': 'settings', '🧪': 'flask', '📚': 'book', '🚪': 'logout', '🗑': 'trash', '🗑️': 'trash', '⭐': 'star', '📡': 'activity' };
  function stripEmoji(s) {
    const out = s.replace(EMOJI, '');
    return out === s ? s : out.replace(/^[ \u00A0·]+(?=\S)/, '');
  }

  const PATHS = {
    links: ['M8 3 4 7l4 4', 'M4 7h16', 'm16 21 4-4-4-4', 'M20 17H4'],
    percent: ['M19 5 5 19', 'M6.5 9a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z', 'M17.5 20a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z'],
    zap: ['M4 14a1 1 0 0 1-.8-1.6l9.9-10.2a.5.5 0 0 1 .9.5l-1.9 6A1 1 0 0 0 13 10h7a1 1 0 0 1 .8 1.6l-9.9 10.2a.5.5 0 0 1-.9-.5l1.9-6A1 1 0 0 0 11 14Z'],
    star: ['M11.5 2.3a.5.5 0 0 1 1 0l2.3 4.7a2.1 2.1 0 0 0 1.6 1.2l5.2.7a.5.5 0 0 1 .3.9l-3.7 3.6a2.1 2.1 0 0 0-.6 1.9l.9 5.1a.5.5 0 0 1-.8.6l-4.6-2.4a2.1 2.1 0 0 0-2 0L6.4 21a.5.5 0 0 1-.8-.6l.9-5.1a2.1 2.1 0 0 0-.6-1.9L2.2 9.8a.5.5 0 0 1 .3-.9l5.2-.8a2.1 2.1 0 0 0 1.6-1.1Z'],
    bot: ['M12 8V4H8', 'M6 8h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2Z', 'M2 14h2', 'M20 14h2', 'M9 13v2', 'M15 13v2'],
    menu: ['M4 6h16', 'M4 12h16', 'M4 18h16'],
    flask: ['M14 2v6a2 2 0 0 0 .2.9l5.5 10.7a1.7 1.7 0 0 1-1.5 2.4H5.8a1.7 1.7 0 0 1-1.5-2.4L9.8 8.9A2 2 0 0 0 10 8V2', 'M8.5 2h7', 'M7 16h10'],
    settings: ['M20 7h-9', 'M14 17H5', 'M17 20a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z', 'M7 10a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z'],
    refresh: ['M3 12a9 9 0 0 1 15-6.7L21 8', 'M21 3v5h-5', 'M21 12a9 9 0 0 1-15 6.7L3 16', 'M8 16H3v5'],
    activity: ['M22 12h-4l-3 9L9 3l-3 9H2'],
    book: ['M12 7v14', 'M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3Z'],
    sparkle: ['M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2Z'],
    pin: ['M12 17v5', 'M9 10.8a2 2 0 0 1-1.1 1.8l-1.8.9A2 2 0 0 0 5 15.2V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.8a2 2 0 0 0-1.1-1.7l-1.8-.9a2 2 0 0 1-1.1-1.8V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1Z'],
    user: ['M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8Z', 'M5 21a7 7 0 0 1 14 0'],
    bell: ['M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9', 'M10.3 21a1.9 1.9 0 0 0 3.4 0'],
    lock: ['M5 11h14v10H5Z', 'M8 11V7a4 4 0 0 1 8 0v4'],
    logout: ['M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4', 'm16 17 5-5-5-5', 'M21 12H9'],
    trash: ['M3 6h18', 'M8 6V4h8v2', 'M19 6l-1 15H6L5 6'],
  };
  function icon(React, name, size = 20, props = {}) {
    return React.createElement('svg', { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.6, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true, ...props },
      ...(PATHS[name] || []).map((d, i) => React.createElement('path', { key: i, d })));
  }
  // знак Bridge: дві біржі й міст між ними
  function mark(React, color, ink, size = 26) {
    const e = React.createElement;
    return e('svg', { className: 'ok-mark', width: size, height: size, viewBox: '0 0 26 26', fill: 'none', role: 'img', 'aria-label': 'Okavo Bridge' },
      e('circle', { cx: 5, cy: 17, r: 3, stroke: color, strokeWidth: 2.2 }),
      e('circle', { cx: 21, cy: 17, r: 3, fill: color }),
      e('path', { d: 'M5 13.5C8 7 18 7 21 13.5', stroke: ink, strokeWidth: 2.2, strokeLinecap: 'round' }));
  }

  // обгортка React.createElement для нових виглядів: той самий елемент, але написи без емодзі
  function makeCe(React, look) {
    if (look === 'classic') return React.createElement;
    const clean = (c) => {
      if (Array.isArray(c)) return c.map(clean);
      if (typeof c !== 'string') return c;
      const t = c.trim();
      if (ICON_FOR[t]) return icon(React, ICON_FOR[t], 14, { style: { display: 'inline-block', verticalAlign: '-2px' } });
      const out = stripEmoji(c);
      return out.trim() ? out : c; // самотній незнайомий значок лишаємо, щоб кнопка не стала порожньою
    };
    return (type, props, ...children) => React.createElement(type, props, ...children.map(clean));
  }

  /* ── рядок зв'язки: що показати (числа ті самі, що в таблиці) ── */
  const num = (v) => (v === null || v === undefined || v === '' || !Number.isFinite(+v) ? null : +v);
  const uk = (v, d) => v.toLocaleString('uk-UA', { minimumFractionDigits: d, maximumFractionDigits: d });
  const signed = (v, d) => (v === null ? '—' : (v > 0 ? '+' : v < 0 ? '−' : '') + uk(Math.abs(v), d));
  const price = (p) => (p === null ? '' : uk(p, p >= 1000 ? 0 : p >= 100 ? 2 : p >= 1 ? 3 : 4));
  const quotePrice = (q, side) => {
    if (!q) return null;
    const x = num(side === 'buy' ? q.ask : q.bid);
    return x && x > 0 ? x : num(q.futMark) || num(q.last);
  };
  /* результат після комісій за відкриття Й закриття. execNet і netEdge віднімають лише відкриття:
     відбір і статус рахуються по них, а людині показуємо це число. */
  function rtNet(r) {
    const exec = num(r.execNet), net = num(r.netEdge), edge = num(r.edge);
    if (exec !== null) return exec - (num(r.execFee) || 0);
    return net !== null && edge !== null ? 2 * net - edge : null;
  }

  function rowModel(r, kind, look) {
    const funding = kind === 'funding';
    const exec = num(r.execNet), net = funding ? num(r.netEdge) : rtNet(r);
    const main = funding && exec !== null ? exec : net !== null ? net : num(r.edge);
    const note = kind === 'funding' ? 'за 8 год, без комісій'
      : exec !== null ? 'після комісій за вхід і вихід'
        : net !== null ? 'оцінка, після комісій за вхід і вихід' : 'оцінка, без комісій';
    const sure = kind === 'funding' || exec !== null;
    const long = r.longVenue || r.buyVenue || '—', short = r.shortVenue || r.sellVenue || '—';
    const sub = (venue, side) => {
      if (kind === 'funding') {
        // longVenue — там ставка нижча, shortVenue — вища
        const a = num(r.fa), b = num(r.fb);
        if (a === null || b === null) return '';
        return signed(side === 'buy' ? Math.min(a, b) : Math.max(a, b), 3) + '%';
      }
      const q = [r.a, r.b].find((x) => x && x.venue === venue);
      return price(quotePrice(q, side));
    };
    const value = main === null ? '—' : look === 'simple' ? signed(main * 10, 2) + ' $' : signed(main, kind === 'funding' ? 3 : 2) + '%';
    return {
      sym: r.sym, main, value, note, sure,
      tone: main === null || !sure || main === 0 ? 'mu' : main > 0 ? 'up' : 'dn',
      from: { venue: long, sub: sub(long, 'buy') }, to: { venue: short, sub: sub(short, 'sell') },
    };
  }

  /* ── список зв'язок замість широкої таблиці («Міст» і «Простою мовою») ── */
  function Rows({ React, look, kind, rows, expanded, onToggle, onMenu, pinned, onPin, detail }) {
    const e = React.createElement;
    const end = (label, x, cls) => e('div', { className: 'ok-end ' + cls }, e('span', null, label + x.venue), e('small', null, x.sub));
    return e('div', { className: 'ok-rows' }, rows.map((r) => {
      const m = rowModel(r, kind, look), open = expanded === r.id;
      const futures = kind === 'funding' || kind === 'futures';
      const buy = look === 'simple' ? (kind === 'funding' ? 'Long ' : 'купити ') : (futures ? 'Long ' : '');
      const sell = look === 'simple' ? (kind === 'funding' ? 'Short ' : 'продати ') : (futures ? 'Short ' : '');
      return e('article', { key: r.id, className: 'ok-row' + (open ? ' is-open' : '') },
        e('div', {
          className: 'ok-row-main', role: 'button', tabIndex: 0, 'aria-expanded': open,
          onClick: () => onToggle(r.id),
          onKeyDown: (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); onToggle(r.id); } },
          onContextMenu: (ev) => { ev.preventDefault(); onMenu && onMenu(r, { x: ev.clientX, y: ev.clientY }); },
        },
          e('div', { className: 'ok-hd' },
            e('b', null, m.sym),
            e('button', { type: 'button', className: 'ok-pin' + (pinned && pinned.has(r.full) ? ' on' : ''), title: 'Закріпити', onClick: (ev) => { ev.stopPropagation(); onPin && onPin(r.full); } }, icon(React, 'pin', 14)),
            e('strong', { className: 'ok-' + m.tone }, m.value),
            e('small', null, look === 'simple' && kind !== 'funding' ? 'з 1000 $' : '')),
          e('div', { className: 'ok-br' },
            end(buy, m.from, 'l'),
            look === 'simple' ? e('div', { className: 'ok-arrow' }, '→') : e('div', { className: 'ok-bridge', 'aria-hidden': true }, e('i', null), e('u', null), e('i', { className: 'f' })),
            end(sell, m.to, 'r')),
          e('div', { className: 'ok-note' }, m.note)),
        open && e('div', { className: 'ok-detail' }, detail(r)));
    }));
  }

  /* ── підсумок паперового бота ── */
  function BotSummary({ React, running, mode, realized, capital, capitalLeft, daily, maxDaily, open, busy, onStart, onStop }) {
    const e = React.createElement;
    const usd = (v) => uk(v, v % 1 ? 2 : 0) + ' $';
    const meter = (label, text, part) => e('div', { className: 'ok-meter' }, e('div', null, e('span', null, label), e('b', null, text)),
      e('div', { className: 'ok-track' }, e('i', { style: { width: Math.max(0, Math.min(100, part * 100)) + '%' } })));
    return e('section', { className: 'ok-bot' },
      e('small', null, 'Результат на папері'),
      e('div', { className: 'ok-big' }, signed(realized, 2) + ' $'),
      e('p', null, (running ? 'Працює' : 'Зупинений') + '. Справжніх ордерів немає' + (mode !== 'paper' ? ' (режим ' + String(mode).toUpperCase() + ' заблоковано)' : '')),
      meter('Вільний капітал', usd(Math.round(capitalLeft)) + ' з ' + usd(capital), capital ? capitalLeft / capital : 0),
      meter('Втрата за добу', uk(daily, 2) + ' з ' + usd(maxDaily) + ' межі', maxDaily ? daily / maxDaily : 0),
      e('div', { className: 'ok-kv' }, e('span', null, 'Відкриті угоди'), e('b', null, String(open))),
      e('button', { type: 'button', className: 'ok-btn', disabled: busy, onClick: running ? onStop : onStart }, running ? 'Зупинити' : 'Запустити на папері'));
  }

  const CSS = `
.ok-look, .ok-look button, .ok-look input, .ok-look select, .ok-look textarea, .ok-look .csp-nav-btn { font-family: var(--csp-ui-font) !important; letter-spacing: 0 !important; text-transform: none !important; }
.ok-look { font-variant-numeric: tabular-nums; border-radius: 0 !important; }
.ok-look *, .ok-look *::before { box-shadow: none !important; text-shadow: none !important; }
.ok-look button { border-radius: 8px !important; }
.ok-look .csp-nav-icon { display: none; }
.ok-look .csp-nav-btn { border: 0 !important; border-radius: 0 !important; background: transparent !important; color: var(--csp-muted) !important; font-weight: 500 !important; }
.ok-look .csp-nav-btn.csp-nav-active { color: var(--csp-text) !important; box-shadow: inset 0 -2px 0 var(--csp-acc) !important; }
.ok-look .csp-tabs { border-bottom: 1px solid var(--csp-bdr); }
.ok-look .csp-side-rail { background: var(--csp-bg); border: 0; border-right: 1px solid var(--csp-bdr); border-radius: 0; left: 0; top: 0; bottom: 0; width: 60px; }
.ok-look .csp-side-btn { width: 56px; height: 48px; flex-direction: column; gap: 2px; font-size: 10px; border: 0 !important; background: transparent !important; color: var(--csp-muted); }
.ok-look .csp-side-btn.is-active { color: var(--csp-acc); }
.ok-look .csp-side-logo { background: transparent; border: 0; }
.ok-top { display: flex; align-items: center; gap: 8px; min-height: 48px; margin-bottom: 4px; }
.ok-top .ok-name { display: flex; align-items: center; gap: 8px; font-size: 15px; font-weight: 600; white-space: nowrap; cursor: pointer; background: none; border: 0; color: inherit; padding: 0; }
.ok-live { margin-left: auto; display: flex; align-items: center; gap: 6px; font-size: 12px; color: var(--csp-muted); white-space: nowrap; }
.ok-live i { width: 6px; height: 6px; border-radius: 3px; background: currentColor; }
.ok-live.on i { background: #4cc38a; }
.ok-ico { width: 34px; height: 34px; display: inline-flex; align-items: center; justify-content: center; background: transparent; border: 0; color: var(--csp-text); cursor: pointer; padding: 0; }
.ok-tools { display: flex; gap: 6px; align-items: center; margin-bottom: 8px; }
.ok-tools input, .ok-tools select { font-size: 13px; padding: 8px 6px; border-radius: 8px; border: 1px solid var(--csp-bdr); min-width: 0; }
.ok-tools input { flex: 1; width: 60px; max-width: 220px; }
.ok-tools select { flex: 0 0 auto; }
.ok-hint { font-size: 12px; color: var(--csp-muted); margin: 0 0 8px; }
.ok-title { font-size: 22px; font-weight: 500; line-height: 1.2; margin: 4px 0; }
.ok-rows { display: flex; flex-direction: column; }
.ok-row { border-bottom: 1px solid var(--csp-bdr); }
.ok-row-main { padding: 12px 4px 10px; cursor: pointer; }
.ok-hd { display: flex; align-items: center; gap: 8px; }
.ok-hd b { font-size: 15px; font-weight: 600; }
.ok-hd strong { margin-left: auto; font: 500 18px OkMono, monospace; }
.ok-hd small { font-size: 11px; color: var(--csp-muted); }
.ok-hd small:empty { display: none; }
.ok-pin { width: 28px; height: 28px; min-height: 28px !important; display: inline-flex; align-items: center; justify-content: center; background: none; border: 0; padding: 0; color: var(--csp-muted); opacity: .45; cursor: pointer; }
.ok-pin.on { opacity: 1; color: var(--csp-acc); }
.ok-br { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
.ok-end { width: 108px; font-size: 12px; }
.ok-end small { display: block; font: 400 11px OkMono, monospace; color: var(--csp-muted); }
.ok-end.r { text-align: right; }
.ok-bridge { flex: 1; display: flex; align-items: center; }
.ok-bridge i { width: 7px; height: 7px; border-radius: 4px; border: 1.5px solid var(--csp-acc); }
.ok-bridge i.f { background: var(--csp-acc); }
.ok-bridge u { flex: 1; height: 1px; background: var(--csp-acc); opacity: .55; }
.ok-arrow { flex: 1; text-align: center; color: var(--csp-muted); }
.ok-note { font-size: 11px; color: var(--csp-muted); margin-top: 4px; }
.ok-up { color: #4cc38a; } .ok-dn { color: #f07584; } .ok-mu { color: var(--csp-muted); }
.ok-detail { padding: 4px 0 12px; overflow-x: auto; }
.look-simple .ok-up { color: #14764a; } .look-simple .ok-dn { color: #b8354a; }
.look-simple .ok-rows { gap: 8px; }
.look-simple .ok-row { background: var(--csp-card); border: 1px solid var(--csp-bdr); border-radius: 14px; }
.look-simple .ok-row-main { padding: 12px 14px; }
.look-simple .ok-end { flex: 0 0 38%; width: auto; border: 1px solid var(--csp-bdr); border-radius: 8px; padding: 6px 8px; }
.look-simple .ok-end.r { text-align: left; }
.look-simple .ok-end small { color: var(--csp-text); }
.ok-bot { max-width: 520px; margin-bottom: 16px; }
.ok-bot > small, .ok-bot > p { font-size: 12px; color: var(--csp-muted); margin: 0; }
.ok-big { font: 500 40px/1.15 OkMono, monospace; }
.ok-meter { margin-top: 14px; font-size: 13px; }
.ok-meter > div:first-child, .ok-kv { display: flex; justify-content: space-between; gap: 8px; }
.ok-meter b, .ok-kv b { font: 500 13px OkMono, monospace; }
.ok-track { height: 4px; border-radius: 2px; background: var(--csp-bdr); margin-top: 8px; }
.ok-track i { display: block; height: 4px; border-radius: 2px; background: var(--csp-acc); }
.ok-kv { margin-top: 14px; padding-bottom: 8px; border-bottom: 1px solid var(--csp-bdr); font-size: 13px; }
.ok-btn { width: 100%; height: 44px; margin-top: 16px; font-size: 14px; font-weight: 600; background: var(--csp-text); color: var(--csp-bg); border: 0; cursor: pointer; }
.ok-looks { display: grid; gap: 8px; }
.ok-looks button { display: block; text-align: left; padding: 10px 12px; min-height: 52px; background: transparent; color: var(--csp-text); border: 1px solid var(--csp-bdr); cursor: pointer; }
.ok-looks button.on { border-color: var(--csp-acc); }
.ok-looks b { display: block; font-size: 13px; }
.ok-looks small { font-size: 11px; color: var(--csp-muted); }
.ok-look .csp-splash { background: var(--csp-bg); }
.ok-look .csp-splash-card { background: none; border: 0; display: flex; flex-direction: column; align-items: center; gap: 12px; }
.ok-look .csp-splash-title { font-size: 20px; font-weight: 600; color: var(--csp-text); text-transform: none !important; letter-spacing: 0 !important; }
@media (min-width: 761px) {
  .ok-look.csp-app { padding-left: 80px !important; }
  .ok-look .ok-rows { max-width: 860px; }
}
@media (max-width: 760px) {
  .ok-look.csp-app { padding: 0 12px 76px !important; }
  .ok-look .csp-side-rail { top: auto; left: 0; right: 0; bottom: 0; width: auto; height: calc(60px + env(safe-area-inset-bottom)); padding: 0 0 env(safe-area-inset-bottom); gap: 0; border: 0; border-top: 1px solid var(--csp-bdr); }
  .ok-look .csp-side-btn { flex: 1; width: auto; height: 60px; font-size: 10px; }
  .ok-look .csp-tabs { background: var(--csp-bg) !important; margin: 0 -12px 8px !important; padding: 0 6px !important; }
}
`;

  const api = { LOOKS, DEFAULT_LOOK, PALETTES, CSS, normalizeLook, stripEmoji, signed, rtNet, rowModel, makeCe, icon, mark, Rows, BotSummary };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else {
    root.OkavoLook = api;
    const s = root.document.createElement('style');
    s.id = 'okavo-look-css';
    s.textContent = CSS;
    root.document.head.appendChild(s);
  }
})(typeof window !== 'undefined' ? window : globalThis);
