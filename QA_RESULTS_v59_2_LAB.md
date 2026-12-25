# Crypto Screener v59.2 — Test Lab QA

- Version: v59.2 GLOBAL ARBITRAGE ENGINE · TEST LAB FIXED
- Root cause: the Lab runner returned a report with 0 samples whenever no orderbook-evidence snapshots existed.
- Fix: live evidence remains the primary source; when absent, the runner uses a deterministic `SYNTHETIC_QA` fixture so every lab scenario can execute immediately.
- Real evidence path verified: after a valid orderbook snapshot is stored, subsequent runs report `REAL_LIVE_EVIDENCE`.

## Scenarios tested

| Scenario | Result |
|---|---|
| Baseline | PASS — 250 samples |
| Latency stress | PASS — 250 samples |
| Slippage stress | PASS — 250 samples |
| Partial fill | PASS — 250 samples |
| One-leg reject | PASS — rejects exercised |
| Stale data | PASS — 100% forced stale rejection |
| Depth shortage | PASS — depth rejections exercised |
| Combined stress | PASS — 250 samples |

Live evidence fallback is explicitly labeled `SYNTHETIC QA`; it is not treated as real exchange execution evidence.
