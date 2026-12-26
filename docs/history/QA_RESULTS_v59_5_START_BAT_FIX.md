# Crypto Screener v59.6 — START.BAT ROBUST FIX

## Cause
The previous `start.bat` only ran `node server.mjs`; it did not open the browser and it did not handle an already-running server on port 8787.

## Fix
`start.bat` now:
1. checks that Node.js is available;
2. checks `/api/health` first and reuses an already-running Crypto Screener server;
3. starts `server.mjs` in a separate minimized console when needed;
4. waits for the health endpoint to become ready;
5. automatically opens `http://127.0.0.1:8787/` in the default browser;
6. prints a clear error instead of silently failing if the server cannot start.

## Test Lab
The v59.4 Test Lab file-mode fix is retained: direct `file://` opening uses the deterministic local SYNTHETIC QA runner, while the HTTP server path uses the server Lab API and live evidence when available.
