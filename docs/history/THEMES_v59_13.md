# Crypto Screener v59.13 — Signature Themes

## Selected logo
The header now uses a custom SVG mark inspired by the chosen concept #3 (orbital chart-link / C-form with candlesticks), in cyan→blue→violet.

## New original skins
- **Vector Pulse** — palette/style derived from concepts 2/4/7: cyan, electric blue, coral-red, angular/vector controls.
- **Quantum Prism** — palette/style derived from concepts 3/5/8: violet, deep blue, mint/teal, orbital/glow controls.

## Theme selection
Theme selection was removed from the main menu. All themes are now only in **Profile → Settings → Theme**, grouped into Exchange Signature profiles and Author profiles.

## Cache/build fix
`start.bat` now requires an exact `BUILD_ID` from `/api/health`, so a stale server from an older folder/version will not be reused. The launcher also adds a cache-busting query parameter.


## v59.14 UI signature update
- Logo placement: left vertical rail (Variant 7).
- Startup splash: premium ChartLink-style loading screen (Variant 10).
- Direct-file UTF-8: HTML now declares UTF-8 at document level.
