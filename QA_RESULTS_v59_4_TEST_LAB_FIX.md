# QA Results — Crypto Screener v59.6

## Test Lab fix
- Standard Quick Test no longer requires pre-existing snapshots.
- Advanced scenario buttons no longer disable themselves when snapshot count is zero.
- When the HTML is opened directly via `file://`, Lab runs through a deterministic local SYNTHETIC QA runner and persists reports in `localStorage`.
- When the local server is available, Lab prefers `/api/lab/run`; server-side synthetic fallback remains available when live evidence is absent.
- `Export JSON` works in file mode via a local download.
- `Reset` works in both file and server modes.

## Scenario matrix
Baseline · Latency · Slippage · Partial Fill · One-leg Reject · Stale · Depth Shortage · Combined Stress.

## Safety
Synthetic results are labeled `SYNTHETIC_QA`; they are not presented as live exchange execution.
