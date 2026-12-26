# Бібліотеки

Незмінені офіційні збірки з реєстру npm (`npm pack`, цілісність пакетів перевірив npm). Ліцензії — MIT, файли `LICENSE-*` поруч.

| Файл | Пакет | SHA-256 |
|---|---|---|
| `react.production.min.js` | react@18.2.0, `umd/` | `4b4969fa4ef3594324da2c6d78ce8766fbbc2fd121fff395aedf997db0a99a06` |
| `react-dom.production.min.js` | react-dom@18.2.0, `umd/` | `21758ed084cd0e37e735722ee4f3957ea960628a29dfa6c3ce1a1d47a2d6e4f7` |
| `chart.umd.js` | chart.js@4.4.1, `dist/` | `74401d738dd3e03ee5dfb3b6841210fe2c4ead8a960c4011ca4ba0b78a9fd8f3` |
| `supabase.js` | @supabase/supabase-js@2.45.4, `dist/umd/` (та сама версія, що в Okavo Pilot) | `8596965fe918e656600a1b568d3a168f5c0d3d22a600886bb6f44a6555db01e7` |

Тести `qa_fees_v61` і `qa_auth_v62` звіряють ці суми: підмінений файл провалить тести.
Оновлення: завантажте нову версію (`npm pack <пакет>@<версія>`), замініть файл, оновіть суму тут і в `qa_fees_v61.mjs`.
