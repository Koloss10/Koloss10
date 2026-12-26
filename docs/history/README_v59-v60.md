# v60.1 = v59.14 (теми, логотип, splash, launcher) + виправлення й серверний бот з v60 — див. CHANGELOG_v60.md. Тести: `node run_all_qa.mjs` (`--fast` без 24-год симуляції, `--ui` — реальний UI-тест, потребує `cd tools/ui_smoke && npm install`).

## v59.14 changes
- Variant 7 logo rail with selected ChartLink logo.
- Variant 10 premium startup splash.
- Direct HTML opened by file:// now declares UTF-8 to prevent Ukrainian mojibake.
- Starter/server build id advanced to v59.14 so old servers are rejected.

# Crypto Screener v59.12 — Exchange Themes + Test Lab + Settings Fix

## Запуск
1. Розпакуйте архів у нову окрему папку.
2. Запустіть `start.bat` подвійним кліком.
3. Скрипт сам дочекається сервера, вибере вільний порт 8787–8797 і автоматично відкриє Screener.
4. Якщо сервер уже запущений, `start.bat` просто відкриє існуючу сторінку без запуску другого процесу.

## Для звичайного користувача
Основна навігація навмисно спрощена. Складні дослідницькі інструменти знаходяться у `Профіль → Лабораторія` або `Налаштування → Лабораторія`.

У Bot використовуйте `Стандартні` налаштування та пресет агресивності. `Розширені` відкривають повний набір execution/risk/lifecycle параметрів.

У Test Lab використовуйте `Стандартний` режим для одного-двох кліків. `Розширений` потрібен для детального stress-тесту.

## Безпека
v59 не виконує live trading. Live order endpoint жорстко заблокований. Withdraw/Transfer не використовуються.

## QA
Дивіться `QA_RESULTS_v59.md`, `QA_RESULTS_v59_2_LAB.md`, `QA_RESULTS_v59_11_THEMES.md`, `THEMES_v59_11.md` та `GLOBAL_UPGRADE_v59.md`. v59.12 містить попередні виправлення Wiki/Terminal white-screen guard, функціональні профілі Bot, виправлений Test Lab та fix білого екрана в Налаштуваннях (`accent is not defined`).

## v59.12 Test Lab
Test Lab now works when the HTML is opened directly from disk (`file://`). It uses a deterministic local SYNTHETIC QA runner when server API is unavailable or no live snapshots exist, while still preferring live/server evidence when available.


## v59.12 Exchange Themes

Повернуті всі старі теми, які не були вказані для видалення: **Темна, Сіра, Термінал, Navy, Amber, Світла, Контраст, Океан**.

Додані/уточнені пʼять exchange-inspired профілів: **Binance, KuCoin, HTX, Bitget, OKX**. Вони зроблені як палітри Crypto Screener, а не як копія біржового layout.

- **Binance** — near-black / graphite, `#fcd535` yellow accent, green/red market status.
- **KuCoin** — near-black canvas with green functional controls, tighter panels, and green-forward active states.
- **HTX** — navy/blue-black canvas, mint/green primary actions, purple `#7A5CFF` active navigation/brand treatment, softer rounded panels.
- **Bitget** — black/navy canvas, mint `#20E0A2` primary actions with cyan `#00F0FF` brand treatment, rounded airy controls and cyan/mint active gradient.
- **OKX** — near-black monochrome trading-terminal style, white active control, minimal nav treatment, restrained green/red market states.

**Автотема:** темна системна схема → **Binance**, світла системна схема → **Світла**.

Старі `localStorage`-ключі підтримуються: якщо збережена тема існує в наборі тем — вона залишається; невідоме значення безпечно переходить у `auto`.


**Швидкий вибір:** у верхній панелі головного екрана додано селектор теми з групами **Біржі** та **Мої теми**, щоб біржові теми були видимі одразу після запуску.


## v59.12 Signature Themes
The theme system now includes five exchange-inspired skins under original names: Midnight Gold, Emerald Ledger, Navy Prism, Aqua Circuit, Mono Edge. Legacy themes remain available. Each skin defines a minimum readable font size, UI font stack, button geometry, icon language and themed navigation glyphs. `THEME_PREVIEW_v59_12.html` is included for side-by-side review. The launcher requires the exact v59.12 server and adds a build query to prevent stale server/browser theme versions from being reused.
