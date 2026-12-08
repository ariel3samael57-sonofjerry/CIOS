# Volatility-adjusted sizing simulator (jobs #6037 / #5490)

`krakenbot/evolve/vol_sizing_sim.py` — paper only, read-only. `vol_target.py` returns one size
for one volatility reading; this replays real trades through an equity curve.

Trades: long-only SMA fast/slow crossover on Kraken 15m bars (fee 0.26%/side), each with the
ATR% (14-bar mean true range / close) known at entry. Trades from all files are replayed in
exit-time order, sequentially (overlapping positions are not modelled). `fixed` and `invvol`
(`min(max_f, risk / atr_pct)`) are compared at equal average exposure.

```
python3 -m krakenbot.evolve.vol_sizing_sim data/ohlc/*_15.csv [--fast 10 --slow 30 --risk 0.005]
```

## Real-data run (2026-12-08, 93 files, ~17 days, SMA 10/30)

2,920 trades, mean exposure 0.752.

| Rule | Final equity | Max drawdown | Worst single trade |
|---|---|---|---|
| fixed 0.752 | ~3.3e-06 | ~100% | -29.7% |
| invvol (risk 0.005) | ~2.7e-06 | ~100% | -16.3% |

Both rules end near zero: SMA 10/30 loses after fees on this data, so no sizing rule rescues
it. Inverse-vol sizing cut the worst single-trade equity hit by 45% but did not change the
outcome. Use it to cap tail risk on a strategy that already has an edge, not as a source of edge.
