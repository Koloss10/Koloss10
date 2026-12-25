# QA v59.14 — Logo Rail + Splash + UTF-8

- Variant 7 logo placement: PASS — selected ChartLink/candlestick logo lives in the left vertical rail.
- Variant 10 startup splash: PASS — premium loading overlay shown on startup.
- Direct `file://` UTF-8: PASS — HTML has explicit UTF-8 document metadata and Ukrainian strings decode correctly.
- Starter build identity: PASS — launcher requires `v59.14-20260921-logo-rail-splash-utf8`.
- Server build identity: PASS — `/api/health` reports matching v59.14 build.
- Launcher cache busting: PASS.
- Theme regression: 16/16 PASS.
- UX/Lab regression: 27/27 PASS.
- Global regression: PASS.
- Server smoke: `/api/health` 200; served HTML contains doctype + UTF-8 meta + v59.14.
- Old test-state snapshots were removed from this archive.
