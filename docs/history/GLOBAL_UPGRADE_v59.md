# Crypto Screener v59 — GLOBAL UX / LAB UPGRADE

## UX structure
- Main navigation now keeps only primary user-facing tabs: Funding, Basis, Spot↔Spot, Futures↔Futures, Futures↔Spot, Signals, Watchlist, Alerts, Bot.
- Research/engineering modules moved to **Profile → Laboratory** and are also reachable from **Settings → Laboratory**: Replay, Backtest, Diagnostics, System Health, Risk, Arb Engine, Test Lab.
- Bot settings support **Standard / Advanced** modes.
- Bot has three aggression presets: Conservative, Balanced, Aggressive.
- Test Lab supports **Standard / Advanced** modes.
- Tooltips/help text are added to bot fields and Settings cards.

## Test Lab fix
- Added explicit **Refresh + Capture** flow so the lab can refresh market data before taking a snapshot.
- Added guarded capture retry when fresh cross rows arrive.
- Standard mode exposes one-click Quick Test, Full Test and Export.
- Advanced mode exposes loops, latency, slippage, partial fill, one-leg reject and hedge penalty controls.

## Wiki upgrade
Wiki now contains sections for overview, tabs, settings, bot, laboratory, terms and FAQ, with inline SVG mini-diagrams for workflow, child-orders, recovery and Standard/Advanced modes.

## Execution / safety
- Live order endpoint remains hard blocked.
- Funding/Basis remain research-only for the current bot execution mode.
- Execution evidence requires fresh book evidence before PAPER_READY.
- Strategy, Risk and Execution are treated as separate conceptual layers.

## Validation performed
- server syntax check: PASS
- all inline HTML JS syntax: PASS
- UX/Lab static checks: 27/27 PASS
- calculator random cases: 100,000 PASS; 0 bad
- execution planner random plans: 250,000 PASS; 0 violations
- execution planner stress: 1,000,000 PASS; 0 bad
- recovery QA: 100,000 per scenario; terminal reconciliation PASS
- global integration QA: 20/20 PASS
- full stress QA: 50,000 settings iterations and all integration checks PASS
- clean server startup: HTTP 200 / health PASS
- clean Lab snapshot + baseline run: PASS (250/250 executable on synthetic executable fixture)

## Important limit
The Lab's synthetic fixture confirms engine behavior; it does not prove real exchange fill performance. Real private API/Testnet behavior remains a separate next-stage validation.

## v59.1 — Global QA / Wiki / Bot preset fix

- Added guarded theme normalization so an unknown persisted `theme` key falls back to `auto` instead of breaking render.
- Added an application-level React render error boundary with a recovery action that clears the app theme/settings state and reloads instead of leaving a plain white screen.
- Hardened Wiki term rendering with a safe `WIKI_TERMS` filter.
- Added the explicit `🟩 Термінал` Wiki section and navigation entry so Terminal/theme behavior is documented and reachable.
- Gave every Wiki SVG diagram its own marker ID to avoid cross-diagram SVG ID collisions.
- Bot aggression presets are now real behavior profiles, not labels only:
  - **Обережний:** size ×0.65, max-total ×0.75, child-order ×0.60, capital budget 70%, stricter NET/depth, max 2 open, 30 s cooldown, tighter TP/SL profile.
  - **Збалансований:** standard 1× sizing, capital budget 85%, medium execution gates, max 3 open, 15 s cooldown.
  - **Агресивний:** size ×1.25, max-total ×1.20, child-order ×1.20, capital budget 95%, softer gates, max 5 open, 5 s cooldown, wider residual/SL tolerance.
- The selected preset is persisted through `/api/bot/config` and is consumed by Paper Bot sizing/capital/cooldown/gating logic.
- Added Advanced-only overrides for size, total-notional multiplier, child-order multiplier and capital utilization.

## v59.1 validation
- HTML inline JS syntax: **PASS** (1 inline application script).
- `server.mjs` syntax: **PASS**.
- v59.1 targeted QA: **10/10 PASS**.
- UX/Lab QA: **27/27 PASS**.
- Global integration QA: **20/20 PASS**.
- Full stress QA: integration **20/20 PASS**, invariant violations **0**.
- Live local API matrix: Conservative / Balanced / Aggressive — **3/3 PASS**, each persisted distinct profile values through `/api/bot/config`.
- Test-generated bot/lab state was removed before release packaging.

## Browser verification limit
The available QA container could not perform a full Chromium click-through against the local app because local navigation/CDN loading is blocked in that environment. The release therefore uses syntax/static QA plus live local server/API verification; the render error boundary is an additional safeguard for browser-side runtime exceptions.
