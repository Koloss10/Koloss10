# Crypto Screener v59.6 — STARTER / LOCAL SERVER QA

## Root cause found in v59.5
`start.bat` assumed that port `8787` was both free and healthy. On Windows, an old Node/Crypto Screener process could keep `8787` occupied while the health check failed, leaving the starter waiting and showing "server did not become ready".

## v59.6 fixes
- First reuses `http://127.0.0.1:8787` only when the current v59.6 `/api/health` responds.
- If `8787` is busy or stale, scans `8787-8797` and selects the first free port.
- Passes selected `PORT` and `HOST` explicitly to `node server.mjs`.
- Waits up to 40 seconds for `/api/health`.
- Opens the selected URL automatically.
- `server.mjs` now reports `PORT_IN_USE` clearly instead of failing with an unhandled listen error.
- Existing `.env` and `OPENAI_API_KEY` loading remain unchanged; the API key is not required for local server startup.

## Verification
- `node --check server.mjs`: PASS
- Local server smoke test on alternate port: PASS
- `/api/health`: PASS, version `v59.6`
- No test state files are included in the clean archive.
