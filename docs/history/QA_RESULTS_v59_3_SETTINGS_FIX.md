# QA Results — Crypto Screener v59.3

## Settings white-screen fix
- Root cause: `SettingsTab` rendered `LaboratoryCenter` with an undeclared `accent` variable.
- Fix: pass `T.acc` explicitly as the laboratory accent.
- Targeted settings regression: PASS.
- All `.mjs` files: syntax PASS.

## Test Lab regression
- Baseline: 250/250 executable
- Latency: 250/250 executable
- Slippage: 250/250 executable
- Partial fill: 250/250 executable
- One-leg reject: 225 executable / 25 rejected
- Stale: 0 executable / 250 rejected
- Depth shortage: 167 executable / 83 rejected
- Combined: 225 executable / 25 rejected
- Source mode: `SYNTHETIC_QA` for clean-state fallback
