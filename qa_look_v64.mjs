// Вигляди інтерфейсу: перемикач не чіпає розрахунки, а нові файли є в обох збірках
import fs from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const L = require('./app/okavo-look.js');
let bad = 0;
const ok = (c, m) => { if (!c) { bad++; console.error('FAIL', m); } };

ok(L.LOOKS.map((l) => l.id).join() === 'mist,clean,simple,classic', 'чотири вигляди');
ok(L.DEFAULT_LOOK === 'mist' && L.normalizeLook(undefined) === 'mist' && L.normalizeLook('dark') === 'mist', 'типовий вигляд «Міст»');
ok(L.normalizeLook('classic') === 'classic', 'старий вигляд зберігається');

ok(L.stripEmoji('💸 Фандінг') === 'Фандінг', 'емодзі прибрано');
ok(L.stripEmoji('Ф’ючерс↔Спот ↑ ★ ✓') === 'Ф’ючерс↔Спот ↑ ★ ✓', 'стрілки й позначки лишаються');
ok(L.stripEmoji('Bot · 3') === 'Bot · 3', 'звичайний текст не змінюється');

const quote = (venue, p) => ({ venue, bid: p - 1, ask: p + 1 });
const fut = L.rowModel({ sym: 'BTC', edge: 0.4, netEdge: 0.3, execNet: null, longVenue: 'Bybit', shortVenue: 'Binance', a: quote('Binance', 200), b: quote('Bybit', 100) }, 'futures', 'mist');
ok(Math.abs(fut.main - 0.2) < 1e-9 && fut.value === '+0,20%' && !fut.sure && fut.tone === 'mu', 'оцінка: комісія за вхід і вихід, не фарбується зеленим');
ok(fut.from.venue === 'Bybit' && fut.from.sub === '101,00' && fut.to.venue === 'Binance' && fut.to.sub === '199,00', 'купівля за ask, продаж за bid');
const ex = L.rowModel({ sym: 'BTC', edge: 0.4, netEdge: 0.3, execNet: -0.1, execFee: 0.2, buyVenue: 'OKX', sellVenue: 'MEXC', a: quote('OKX', 10), b: quote('MEXC', 11) }, 'spot', 'simple');
ok(Math.abs(ex.main + 0.3) < 1e-9 && ex.value === '−3,00 $' && ex.tone === 'dn', 'те саме число, що в таблиці, у доларах з 1000 $');
// приклад з перевірки 31.12: у таблиці було +0,04 %, насправді −0,07 %
ok(Math.abs(L.rtNet({ execNet: 0.04, execFee: 0.11 }) + 0.07) < 1e-9, 'від результату віднімається і комісія за вихід');
ok(L.rtNet({ edge: 0.4 }) === null, 'без комісій нема з чого віднімати');
const fr = L.rowModel({ sym: 'SOL', edge: 0.081, execNet: null, fa: 0.036, fb: -0.045, longVenue: 'Bybit', shortVenue: 'Binance' }, 'funding', 'mist');
ok(fr.from.sub === '−0,045%' && fr.to.sub === '+0,036%' && fr.value === '+0,081%', 'ставки фандингу на своїх боках');
ok(L.rowModel({ sym: 'X' }, 'spot', 'mist').value === '—', 'без даних прочерк');

const R = { createElement: (type, props, ...children) => ({ type, props, children }) };
ok(L.makeCe(R, 'classic') === R.createElement, 'старий вигляд рендериться без обгортки');
const el = L.makeCe(R, 'mist')('b', null, '🤖 Бот', ['📌'], '⚡');
ok(el.children[0] === 'Бот' && el.children[1][0].type === 'svg' && el.children[2] === '⚡', 'написи без емодзі, значки не зникають');

for (const f of ['app/okavo-look.js', 'app/okavo-fonts.js']) {
  ok(fs.readFileSync('server.mjs', 'utf8').includes(`'${f.slice(4)}'`), 'локальний сервер віддає ' + f);
  ok(fs.readFileSync('tools/build_pages.mjs', 'utf8').includes(`'${f}'`), 'онлайн-збірка містить ' + f);
  ok(fs.readFileSync('crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8').includes(`src="${f}"`), 'сторінка підключає ' + f);
}
ok(!/https?:\/\//.test(fs.readFileSync('app/okavo-fonts.js', 'utf8')), 'шрифти не тягнуться з інтернету');

if (bad) process.exit(1);
console.log('PASS вигляди інтерфейсу');
