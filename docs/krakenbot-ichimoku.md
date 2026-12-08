# Ichimoku cloud for paper evolve (job #5842)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/ichimoku.py`: Tenkan (9), Kijun (26), Senkou A and B (52) and Chikou. The Senkou lines
are plotted 26 bars ahead, so the cloud at bar `i` is built only from data up to bar `i - 26` (a test
checks that changing the last bar changes nothing earlier). `ichimoku_trade_returns` goes long when the
close is above the cloud and Tenkan is above Kijun, and exits when the close drops below the cloud or
Tenkan crosses below Kijun, fee per side. Replaces the earlier done Ichimoku jobs (about 20, ids 1656 to
2951), whose only trace on main is `krakenbot/ichimoku.c`. Tests: `tests/krakenbot-ichimoku.sh` (12
tests).

Run: `python3 -m krakenbot.evolve.ichimoku ~/cios/data/ohlc/*_15.csv`

## Result (2026-12-08): 93 Kraken 15m files, 0.26 % fee per side

| rule | trades | mean net / trade | win rate |
|---|---|---|---|
| Ichimoku (above cloud and Tenkan > Kijun) | 2,328 | -0.18 % | 23.8 % |
| SMA 10/30 crossover | 2,971 | -0.35 % | 21.9 % |

## Reading it

- The Ichimoku rule loses about half as much per trade as SMA 10/30 and wins a little more often, with
  fewer trades, because it demands cloud and Tenkan/Kijun agreement before entering.
- It is still negative after fees on this window (about 17 days, one regime), so this is a cleaner
  trend filter, not an edge. The 52 + 26 bar warm-up also leaves less data per file.
- Caveats: pooled across 93 pairs of very different liquidity; no slippage; the standard 9/26/52/26
  settings only.
