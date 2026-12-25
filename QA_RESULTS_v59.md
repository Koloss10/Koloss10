# QA RESULTS — v59 GLOBAL ARBITRAGE ENGINE

## Static / runtime
- server.mjs: PASS (v59.1)
- 1 inline HTML application script: PASS
- clean runtime startup: PASS
- GET /: HTTP 200
- GET /api/health: PASS
- GET /api/qa/selftest: PASS
- POST /api/qa/full-stress (10,000 loops): PASS

## UX / Lab audit
27/27 PASS, including:
- research tabs removed from main navigation
- Laboratory section in Profile and Settings
- Bot Standard / Advanced
- 3 Bot aggression presets
- Bot tooltips
- Test Lab Standard / Advanced
- Refresh + Capture
- Quick / Full test actions
- Wiki Settings section
- Wiki diagrams
- expanded terminology
- Signals → Arbitrage Chart

## Calculator
100,000 randomized cases: 0 bad.
Deterministic modes: Spot, Futures, Futures↔Spot, Funding, Basis — PASS.

## Capacity / planner
250,000 random plans: 0 invariant violations.
1,000,000 planner stress iterations: 0 bad.
Deterministic planner cases: 10/10 PASS.

## Recovery
100,000 scenarios per stress mode. All runs reconcile into terminal states. Worst-case deliberately allows recovery failures, which are exposed as residual/recovery outcomes rather than hidden.

## Full Screener ↔ Bot integration
20/20 static/integration checks PASS.
50,000 bot-setting stress iterations PASS.
Order modes covered: MARKET / LIMIT / IOC_LIMIT / FOK_LIMIT.
Sources covered: Signals / Whitelist / Watchlist and combinations.
Market modes covered: Spot↔Spot / Futures↔Futures / Futures↔Spot.

## Test Lab runtime fixture
Clean v59.1 server accepted a synthetic executable snapshot and returned a baseline report with 250/250 executable iterations, 0 rejects.

## Release rule
This package is PRE-LIVE QA only. Real order submission remains hard blocked; no withdrawal/transfer path is enabled.

## v59.1 Fix QA
- Release label: `v59.1 GLOBAL ARBITRAGE ENGINE · UX/LAB FIXED`.
- Inline application JS syntax: PASS (1 inline script).
- Targeted v59.1 QA: 10/10 PASS.
- Terminal theme input is normalized; unknown persisted theme keys fall back to `auto`.
- React render error boundary is present to replace an unhandled white screen with a recovery panel.
- Wiki `WIKI_TERMS` rendering is type-guarded; Wiki includes the explicit Terminal section.
- Wiki SVG arrow markers use per-diagram IDs.
- Bot presets now control sizing, total notional, child-order size, capital utilization, TP/SL and execution gates.
- Live local API matrix verified all three profiles: Conservative / Balanced / Aggressive = 3/3 PASS.
- v59.1 full stress integration: 20/20 PASS; invariant violations: 0.

## Browser verification limitation
Direct Chromium click-through could not be completed in the available QA environment because local navigation/CDN requests were blocked. Static syntax, server startup, API persistence and stress/integration checks were executed instead.
