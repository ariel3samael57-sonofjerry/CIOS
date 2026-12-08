# Parabolic SAR for paper evolve (jobs #5403 / #2537)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/parabolic_sar.py`: Wilder's stop-and-reverse (`psar`, acceleration 0.02 to 0.2 in steps of
0.02, SAR never inside the previous two bars' range) and `psar_trade_returns` (long on a flip up, out on the
flip down, fee per side, same accounting as `wf_stability.sma_trade_returns`). Replaces the earlier done jobs
#1670/#1963/#2194/#2537/#2612, whose only trace on main is a 320-byte `paper/sar_sim.c`. Tests:
`tests/krakenbot-parabolic-sar.sh` (10 tests).

Run: `python3 -m krakenbot.evolve.parabolic_sar ~/cios/data/ohlc/*_15.csv`

## Result (2026-12-08): 93 Kraken 15m files, 0.26 % fee per side

| rule | trades | mean net / trade | win rate |
|---|---|---|---|
| Parabolic SAR (0.02 / 0.02 / 0.2) | 5,828 | -0.41 % | 24.2 % |
| SMA 10/30 crossover | 2,971 | -0.35 % | 21.9 % |

## Reading it

- Parabolic SAR flips about twice as often as SMA 10/30 and wins slightly more often, but loses about the
  same per trade (-0.41 % against -0.35 %): the fee on the extra trades eats the gain.
- Neither makes money on this window (about 17 days, one regime). SAR is better suited as a trailing exit
  on a position another rule opened than as a stand-alone entry rule.
- Caveats: pooled across 93 pairs of very different liquidity; no slippage; default acceleration only.
