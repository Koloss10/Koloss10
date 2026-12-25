# Crypto Screener v59.12 — Signature Themes

## Біржові skins → власні назви
- **Midnight Gold** — Binance-inspired: щільний graphite canvas, жовтий action, square controls, чітка ієрархія даних.
- **Emerald Ledger** — KuCoin-inspired: майже чорний canvas, emerald як functional/confirmation color, rounded controls, grid/ledger rhythm.
- **Navy Prism** — HTX-inspired: navy/blue-black canvas, mint actions, purple active chrome, м'які панелі.
- **Aqua Circuit** — Bitget-inspired: dark navy/black, cyan brand + mint actions, airy controls, glow/circuit accents.
- **Mono Edge** — OKX-inspired: чорний/білий monochrome, hairline borders, square controls, мінімум ефектів.

## Старі теми
Збережені: Темна, Сіра, Термінал, Navy, Amber, Світла, Контраст, Океан. Для кожної задано власний системний font stack, мінімальний розмір, геометрію кнопок і icon language.

## Візуальні деталі
Кожен skin тепер задає: `minFs`, `uiFont`, форму/радіус кнопок, стиль активної кнопки, форму theme/icon badge, набір навігаційних символів та letter spacing. Theme font stack керує `--font-mono`, тому inline UI елементи також підхоплюють стиль теми, а не лише зовнішня chrome-оболонка.

## Запуск
Launcher тепер вимагає точну версію `v59.12` від `/api/health` та відкриває URL з `?build=v59.12`. Це прибирає ситуацію, коли `start.bat` повторно підхоплював старий Node server і показував стару тему.

## Дизайн-референси
Орієнтири взято з актуальних офіційних матеріалів/скриншотів бірж: Binance підтверджує оновлену Nova typography, refreshed icons та Midnight Black; KuCoin описує свій green як functional signaling color; Bitget публікує свої бренд-цвети та окремий font family у brand kit; OKX документує dark/light trading themes.
