# v44 real-data QA fixture

- snapshots: 1394
- rows: 139400
- state counts: {'EMPTY': 55760, 'NO_BOOK': 41835, 'REJECT': 41805}
- types: {'funding': 27880, 'basis': 27880, 'spot': 27880, 'futures': 27880, 'futuresSpot': 27880}
- time span: 7210.8s

## Persistent high-gap candidates (data-quality review, NOT execution proof)

| snapshots | avg edge % | max edge % | key |
|---:|---:|---:|---|
| 1394 | 21.3775 | 21.9639 | ('futuresSpot', 'QNT', 'OKX', 'Bitget') |
| 1394 | 21.3417 | 22.0023 | ('futuresSpot', 'QNT', 'OKX', 'Bybit') |
| 1394 | 21.3010 | 21.9831 | ('futuresSpot', 'QNT', 'OKX', 'Binance') |
| 1394 | 21.2209 | 21.9062 | ('futures', 'QNT', 'OKX', 'Binance') |
| 1394 | 21.1860 | 21.8101 | ('futures', 'QNT', 'OKX', 'Bitget') |
| 1394 | 20.9669 | 21.6564 | ('futures', 'QNT', 'OKX', 'Bybit') |
| 1394 | 20.9642 | 21.6756 | ('futures', 'QNT', 'OKX', 'Gate') |
| 1394 | 9.8991 | 10.0613 | ('basis', 'CRO', 'Bitget', 'Bitget') |
| 1394 | 9.5132 | 10.8287 | ('futuresSpot', 'AI', 'Binance', 'OKX') |
| 1394 | 9.5003 | 10.9282 | ('spot', 'AI', 'Binance', 'Bitget') |
| 1394 | 9.4229 | 10.8840 | ('spot', 'AI', 'Binance', 'OKX') |
| 1394 | 9.3516 | 9.4692 | ('futuresSpot', 'CRO', 'Bitget', 'Bybit') |

The archive stores edge/state/persistence/age fields, but many rows lack raw executable order-book evidence; therefore this archive alone must not be used as proof of executable PnL.
