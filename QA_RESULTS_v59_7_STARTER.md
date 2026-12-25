# Crypto Screener v59.7 — STARTER QA

## Root cause fixed
The previous Windows `start.bat` relied on PowerShell HTTP checks and nested `cmd /c` quoting to launch `server.mjs`. On some Windows setups the server process could be started while the starter still failed its readiness check, so the browser was never opened.

## v59.7 fix
- `start.bat` now delegates startup to `launcher.mjs`.
- `launcher.mjs` uses Node.js `fetch()`/`net` directly; it no longer depends on PowerShell for health or port checks.
- Ports `8787..8797` are scanned.
- An already-running v59 server is reused when `/api/health` responds successfully.
- Otherwise the launcher starts `server.mjs` with an explicit `PORT`/`HOST` environment and waits for `/api/health`.
- The browser is opened only after the health endpoint is ready.
- Startup diagnostics are written to `server_start.log` if readiness fails.

## Validation
- `node --check server.mjs`: PASS
- `node --check launcher.mjs`: PASS
- Existing server reuse path: PASS
- Fresh server start + health wait path: PASS on local Node runtime
- Browser-open command path: invoked after successful health
- Test Lab server API remains unchanged.
