// Фандинг «монета + Short»: розрахунок, історія ставок п'яти бірж, відбір монет, файли в обох збірках
import fs from 'node:fs';
import { createRequire } from 'node:module';
import { buildPolicy, CONNECT_HOSTS } from './tools/csp.mjs';
const C = createRequire(import.meta.url)('./app/okavo-carry.js');
let bad = 0;
const ok = (c, m) => { if (!c) { bad++; console.error('FAIL', m); } };
const near = (a, b, m, d = 1e-6) => ok(Math.abs(a - b) < d, `${m}: ${a} ≠ ${b}`);
const DAY = 864e5, NOW = Date.UTC(2027, 0, 2, 6);

near(C.annualRate(0.01, 28800), 10.95, '0,01 % кожні 8 год = 10,95 % на рік');
near(C.annualRate(0.01, 3600), 87.6, 'щогодинна ставка');
ok(C.annualRate(null, 28800) === null, 'немає ставки — немає числа');

// 1000 $, 70 % у монеті, фандинг 10 % на рік, витрати 0,3 %, рік: 70 − 2,1
const x = C.estimate({ annual: 10, cost: 0.3, amount: 1000, days: 365 });
near(x.income, 70, 'дохід'); near(x.costUsd, 2.1, 'витрати'); near(x.net, 67.9, 'лишиться'); near(x.netAnnual, 6.79, '% на всю суму');
near(x.paybackDays, 0.3 / 10 * 365, 'окупність');
ok(C.estimate({ annual: 3, cost: 0.3, amount: 1000, days: 30 }).net < 0, 'за місяць малий фандинг не покриває комісій');
ok(C.estimate({ annual: -5, cost: 0.3, amount: 1000, days: 90 }).paybackDays === null, 'від’ємний фандинг не окупиться');

const q = (venueId, m, o = {}) => ({ venueId, venue: venueId, marketSym: 'S', bid: m * 0.9999, ask: m * 1.0001, last: m, funding: 0.01, interval: 28800, volume: 5e7, ...o });
const fee = (v, k) => (k === 'spot' ? 0.1 : 0.05);
const data = {
  spot: { BTC: { binance: q('binance', 100), bybit: q('bybit', 100) }, ETH: { bybit: q('bybit', 10) }, HOT: { gate: q('gate', 1) }, THIN: { gate: q('gate', 1) }, NEG: { gate: q('gate', 1) }, SAME: { gate: q('gate', 1) }, WIDE: { gate: q('gate', 1, { bid: 0.99 }) } },
  fut: { BTC: { binance: q('binance', 100, { volume: 0 }), bybit: q('bybit', 100, { funding: 0.02 }), okx: q('okx', 100) }, ETH: { bybit: q('bybit', 10, { funding: -0.01 }) }, HOT: { gate: q('gate', 1, { funding: 0.2 }) }, THIN: { gate: q('gate', 1, { funding: 0.9, volume: 1e5 }) }, NEG: { gate: q('gate', 1, { funding: -0.3 }) }, SAME: { gate: q('gate', 2) }, WIDE: { gate: q('gate', 1, { funding: 0.5 }) } },
};
const rows = C.buildRows(data, fee);
ok(!rows.some((r) => r.id === 'BTC:okx'), 'без споту на тій самій біржі пари немає');
ok(!rows.some((r) => r.sym === 'SAME'), 'різні монети з однаковою назвою відкинуто');
const btc = rows.find((r) => r.id === 'BTC:bybit');
near(btc.fee, 0.3, 'комісія: відкриття й закриття двох частин'); near(btc.cost, 0.34, 'плюс різниця купівлі й продажу', 1e-4);

const cfg = { amount: 1000, days: 90 };
let g = C.groupRows(rows, {}, cfg);
ok(g.core.map((v) => v[0].sym).join() === 'BTC,ETH', 'BTC і ETH завжди зверху, навіть з від’ємною ставкою');
ok(g.core[0][0].venueId === 'bybit', 'перша — вигідніша біржа');
ok(g.others.map((v) => v[0].sym).join() === 'HOT', 'інші: без неліквідних, від’ємних і з широким спредом');
ok(C.historyTargets(g).map((r) => r.id).sort().join() === 'BTC:binance,BTC:bybit,ETH:bybit,HOT:gate', 'історію тягнемо лише для показаних');
g = C.groupRows(rows, { 'BTC:binance': { annual: 4, days: 30, daily: [] } }, cfg);
ok(g.core[0][0].venueId === 'binance', 'біржа з історією важливіша за стрибок ставки зараз');
// без історії результат не показуємо: стрибок ставки не можна множити на рік
const R = { createElement: (type, props, ...c) => (typeof type === 'function' ? type(props) : { type, props, c }), Fragment: 'f', useState: (v) => [typeof v === 'function' ? v() : v, () => {}], useEffect: () => {} };
const text = (n) => (Array.isArray(n) ? n.map(text).join(' ') : n && typeof n === 'object' ? text(n.c) : n === null || n === undefined || typeof n === 'boolean' ? '' : String(n));
const screen = text(C.Panel({ React: R, data, feeOf: fee, getJSON: null, storage: { get: () => null, set() {} } }));
ok(/HOT/.test(screen) && /результат не рахую/.test(screen) && !/після комісій/.test(screen), 'без історії немає прогнозу');
near(g.core[0][0].est.income, 700 * 0.04 * 90 / 365, 'дохід рахується за середнім, а не за ставкою зараз');

const list = Array.from({ length: 120 }, (_, i) => ({ t: NOW - i * 8 * 36e5, r: i % 3 ? 0.01 : -0.005 }));
const h = C.historyStats(list, NOW);
near(h.annual, 0.015 * 365, 'середнє за 30 днів'); ok(h.days === 30 && h.daily.length >= 30 && h.daily.length <= 31, 'вікно 30 днів');
near(C.historyStats([...list].reverse(), NOW).annual, h.annual, 'порядок записів не важить');
ok(C.historyStats(list.slice(0, 2), NOW) === null, 'замало записів');
ok(C.historyStats(list.map((e) => ({ ...e, t: e.t - 10 * DAY })), NOW) === null, 'застаріла історія');
ok(C.historyStats(list.slice(0, 12), NOW).days === 4, 'коротка історія чесно називає кількість днів');

const samples = {
  binance: [{ fundingTime: NOW, fundingRate: '0.0001' }], bybit: { result: { list: [{ fundingRateTimestamp: String(NOW), fundingRate: '0.0001' }] } },
  okx: { data: [{ fundingTime: String(NOW), fundingRate: '0.0009', realizedRate: '0.0001' }] },
  bitget: { data: { resultList: [{ fundingRateTimestamp: String(NOW), fundingRate: '0.0001' }] } }, gate: [{ t: NOW / 1000, r: '0.0001' }],
};
for (const [v, j] of Object.entries(samples)) {
  const [e] = C.parseHistory(v, j); near(e.r, 0.01, v + ': ставка у %'); ok(e.t === NOW, v + ': час');
  const u = new URL(C.historyUrl({ venueId: v, marketSym: 'BTCUSDT' }));
  ok(CONNECT_HOSTS.includes(u.origin), v + ': адреса дозволена в CSP');
}
ok(C.parseHistory('bybit', { retCode: 1 }).length === 0 && C.parseHistory('okx', null).length === 0, 'помилка біржі не ламає екран');

const html = fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8'), server = fs.readFileSync('server.mjs', 'utf8');
ok(server.includes("'okavo-carry.js'") && fs.readFileSync('tools/build_pages.mjs', 'utf8').includes("'app/okavo-carry.js'") && html.includes('src="app/okavo-carry.js"'), 'файл є в обох збірках');
ok(html.includes(`content="${buildPolicy(html)}"`), 'CSP актуальний');
ok(/allowFunding=false/.test(server), 'бот фандинг не торгує');
ok(!/order\/create|\/v5\/order|apiKey/i.test(fs.readFileSync('app/okavo-carry.js', 'utf8')), 'модуль не вміє надсилати ордери');

if (bad) process.exit(1);
console.log('PASS фандинг «монета + Short»');
