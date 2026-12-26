// v61: fees, capital, public proxy, local libraries and CSP.
// Each block below was checked by breaking the code on purpose: the test must fail then.
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import { buildPolicy, inlineScripts, withPolicy } from './tools/csp.mjs';

process.env.CS_NO_LISTEN = '1';
process.env.CS_STATE_DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'csf-'));
let T = Date.UTC(2026, 11, 26, 10, 0, 0);
Date.now = () => T;
const S = await import('./server.mjs');
const html = fs.readFileSync('./crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html', 'utf8');
let n = 0;
const ok = (cond, msg) => { n++; assert.ok(cond, msg); };
const near = (a, b, msg) => ok(Math.abs(a - b) < 1e-9, `${msg}: got ${a}, want ${b}`);

// A) the page and the server use one and the same fee table
const pageTable = JSON.parse(html.match(/const FEE_TABLE=(\{.*?\});\n/)[1]);
assert.deepEqual(pageTable, JSON.parse(JSON.stringify(S.FEE_TABLE)), 'FEE_TABLE in HTML must equal FEE_TABLE in server.mjs');
n++;
// published regular-tier rates (26.12.2026): spot 0.10 % taker everywhere, futures 0.05–0.06 %
const PUBLISHED_TAKER = {
  binance: { spot: 0.1, futures: 0.05 }, bybit: { spot: 0.1, futures: 0.055 }, okx: { spot: 0.1, futures: 0.05 },
  bitget: { spot: 0.1, futures: 0.06 }, gate: { spot: 0.1, futures: 0.05 },
};
for (const [v, k] of Object.entries(PUBLISHED_TAKER)) {
  near(S.FEE_TABLE[v].spot.taker, k.spot, `${v} spot taker`);
  near(S.FEE_TABLE[v].futures.taker, k.futures, `${v} futures taker`);
  ok(S.FEE_TABLE[v].spot.maker <= S.FEE_TABLE[v].spot.taker && S.FEE_TABLE[v].futures.maker <= S.FEE_TABLE[v].futures.taker, `${v}: maker <= taker`);
}

// B) the page's own fee functions (taken out of the HTML and run in isolation)
const feeJs = html.slice(html.indexOf('const FEE_TABLE='), html.indexOf('(()=>{if(typeof location', html.indexOf('const FEE_TABLE=')));
const ctx = vm.createContext({});
vm.runInContext(`${feeJs};globalThis.F={crossFeePct,rowLegKinds,botFeeOverrides,feeTablePct};`, ctx);
const F = ctx.F;
near(F.crossFeePct({}, 'binance', 'spot'), 0.1, 'page: spot leg uses spot fee');
near(F.crossFeePct({}, 'binance', 'futures'), 0.05, 'page: futures leg uses futures fee');
near(F.crossFeePct({ crossFees: { bybit: { futures: { taker: 0.04 } } } }, 'bybit', 'futures'), 0.04, 'page: user override');
near(F.crossFeePct({ crossFees: { bybit: { taker: 0.04 } } }, 'bybit', 'futures'), 0.04, 'page: old saved format = futures override');
near(F.crossFeePct({ crossFees: { bybit: { taker: 0.04 } } }, 'bybit', 'spot'), 0.1, 'page: old saved format does not touch spot');
near(F.crossFeePct({ crossFees: { okx: { spot: { taker: 7 } } } }, 'okx', 'spot'), 0.1, 'page: absurd override ignored');
assert.deepEqual(JSON.parse(JSON.stringify(F.rowLegKinds({ type: 'futuresSpot' }))), ['futures', 'spot']); n++;
assert.deepEqual(JSON.parse(JSON.stringify(F.botFeeOverrides({ crossFees: { gate: { spot: { taker: 0.08 } } } }))), { gate: { spot: 0.08 } }); n++;

// C) the bot computes the fee itself and ignores what the page sent
const row = (o = {}) => ({
  id: 'futures:BTC:binance:bybit', sym: 'BTC', type: 'futures',
  a: { venue: 'Binance', venueId: 'binance', bid: 99.99, ask: 100 }, b: { venue: 'Bybit', venueId: 'bybit', bid: 100.6, ask: 100.61 },
  longVenue: 'Binance', shortVenue: 'Bybit', dir: 'x', edge: 0.6, execGross: 0.55, execNet: 0.445, execFee: 0.105, execSlip: 0.02,
  execMaxN: 9000, execState: 'EXECUTABLE', quoteAgeMs: 300, bookAgeMs: 400, dataAgeMs: 400, persistMs: 9000, ...o,
});
const fresh = (cfg = {}) => S.__botTestReset({ maxDailyLossUsd: 0, cooldownMs: 0, ...cfg });
const openPos = () => S.__botTestState().positions.filter((p) => p.status === 'OPEN');
const tick = (rows) => S.botTick({ rows, feedHealthy: true });

near(S.rowFeePct({}, row()), 0.105, 'futures/futures fee = 0.05 + 0.055');
near(S.rowFeePct({}, row({ type: 'spot' })), 0.2, 'spot/spot fee = 0.1 + 0.1');
near(S.rowFeePct({}, row({ type: 'futuresSpot' })), 0.15, 'futures(binance)/spot(bybit) fee = 0.05 + 0.1');
ok(S.rowFeePct({}, row({ a: { venue: 'Kraken', venueId: 'kraken', bid: 1, ask: 1 } })) === null, 'unknown venue has no fee');

fresh(); tick([row({ execFee: 0.0105, execNet: 0.5395 })]);
ok(openPos().length === 1, 'entry still allowed');
near(openPos()[0].feePct, 0.105, 'position keeps the server fee, not the page fee');
near(openPos()[0].expectedPnlPct, 0.55 - 2 * 0.105 - S.rowExitCostPct(row()), 'expected PnL from the server fee');
fresh(); const d = tick([row({ execFee: 0.0105 })]);
ok(d.skipped.FEE_CLIENT_MISMATCH === 1, 'page/server fee mismatch is reported');
{ // a row that loses at the real fee but looks profitable at a 10x smaller page fee must be refused
  const ec = S.rowExitCostPct(row()), g = Math.max(0.31, 0.08 + 2 * 0.105 + ec - 0.02);
  ok(g - 2 * 0.105 - ec < 0.08 && g - 2 * 0.0105 - ec >= 0.08, 'test row sits between the two fee levels');
  fresh(); tick([row({ execGross: g, execNet: g - 0.0105, execFee: 0.0105 })]);
  ok(openPos().length === 0, 'understated page fee cannot push a losing row through the expected-PnL gate');
}
fresh(); tick([row({ type: 'spot', id: 'spot:BTC:binance:bybit', execGross: 0.5, execNet: 0.395 })]);
ok(openPos().length === 0, 'spot row with 0.5 % gross is refused: real spot fees (0.2 % one way) eat it');
fresh(); const u = tick([row({ a: { venue: 'Kraken', venueId: 'kraken', bid: 99.99, ask: 100 }, longVenue: 'Kraken' })]);
ok(openPos().length === 0, 'unknown venue never trades');
fresh({ feeOverrides: { bybit: { futures: 0.02 } } });
near(S.rowFeePct(S.__botTestState().config, row()), 0.07, 'user override (VIP) applied');
const norm = S.normalizeBotConfig({ feeOverrides: { bybit: { futures: 5, spot: -1 }, nope: { spot: 0.1 }, okx: { spot: 0.09 } } });
assert.deepEqual(norm.feeOverrides, { okx: { spot: 0.09 } }, 'invalid overrides dropped'); n++;
ok(u.skipped.FEE_UNKNOWN_VENUE === 1, `unknown venue reported as FEE_UNKNOWN_VENUE, got ${JSON.stringify(u.skipped)}`);

// D) capital the bot reserves (spot needs money on both exchanges)
near(S.requiredBotCapital('spot', 1000, 1), 2200, 'spot: 2 legs fully funded + 10 %');
near(S.requiredBotCapital('spot', 1000, 5), 2200, 'spot ignores leverage');
near(S.requiredBotCapital('futures', 1000, 5), 440, 'futures: 2 margins + 10 %');
near(S.requiredBotCapital('futuresSpot', 1000, 5), 1320, 'futures/spot: spot leg + margin + 10 %');

// E) public data proxy only for exchange market endpoints
ok(S.publicProxyTarget('https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1m') !== null, 'okx candles allowed');
ok(S.publicProxyTarget('https://api.gateio.ws/api/v4/spot/candlesticks?currency_pair=BTC_USDT') !== null, 'gate candles allowed');
for (const bad of ['https://evil.example/api/v5/market/x', 'http://www.okx.com/api/v5/market/candles', 'https://www.okx.com/api/v5/account/balance',
  'https://user:pw@www.okx.com/api/v5/market/x', 'https://www.okx.com:8443/api/v5/market/x', 'https://api.binance.com/sapi/v1/capital/withdraw/apply', 'not a url']) {
  ok(S.publicProxyTarget(bad) === null, `proxy refuses ${bad}`);
}
ok(!/corsproxy|allorigins/.test(html), 'no third-party relays in the page');

// F) libraries are local, unchanged official npm builds; CSP is current
const VENDOR_SHA256 = {
  'react.production.min.js': '4b4969fa4ef3594324da2c6d78ce8766fbbc2fd121fff395aedf997db0a99a06',
  'react-dom.production.min.js': '21758ed084cd0e37e735722ee4f3957ea960628a29dfa6c3ce1a1d47a2d6e4f7',
  'chart.umd.js': '74401d738dd3e03ee5dfb3b6841210fe2c4ead8a960c4011ca4ba0b78a9fd8f3',
};
for (const [f, h] of Object.entries(VENDOR_SHA256)) {
  ok(crypto.createHash('sha256').update(fs.readFileSync(path.join('vendor', f))).digest('hex') === h, `vendor/${f} is the official build`);
  ok(html.includes(`<script src="vendor/${f}"></script>`), `page loads vendor/${f}`);
}
ok(![...html.matchAll(/<script[^>]*src="([^"]+)"/g)].some((m) => /^(https?:)?\/\//.test(m[1])), 'no script from another server');
ok(withPolicy(html) === html, 'CSP is current (run node tools/csp.mjs --write after editing the script)');
const policy = buildPolicy(html);
ok(!/unsafe-inline'[^;]*;/.test(policy.split('; ').find((x) => x.startsWith('script-src'))), 'scripts: no unsafe-inline');
ok(!/unsafe-eval/.test(policy), 'scripts: no eval');
ok(inlineScripts(html).length === 1, 'one inline script, covered by its hash');

console.log(`fees/capital/proxy/csp: ${n} checks PASS`);
