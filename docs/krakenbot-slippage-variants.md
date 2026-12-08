# Slippage model variants (jobs #5036 / #4652 / #4848)

`krakenbot/evolve/slippage_variants.py` - paper only, read-only on cached Kraken OHLC CSVs. The
slippage code already on main is C only and untested; this is a Python harness that replays the
same SMA fast/slow crossover trades under different fill-cost models.

Models (per side): `fixed` (basis points), `range` (k x bar range / close), `impact`
(k x sqrt(order notional / bar quote volume), capped at 5%). A buy pays
`close*(1+fee+slip)`, a sell receives `close*(1-fee-slip)`; fee 0.26%/side.

```
python3 -m krakenbot.evolve.slippage_variants data/ohlc/*_15.csv [--notional 1000]
```

## Real-data run (2026-12-08, 93 files, ~17 days of 15m bars, SMA 10/30, $1000 orders)

2,986 trades. Mean net return per trade, extra round-trip cost versus no slippage, win rate:
- none: -0.349%, 0, 21.5%
- fixed 5 bps: -0.448%, +0.10%, 20.8%
- fixed 10 bps: -0.548%, +0.20%, 19.9%
- range 0.1: -0.522%, +0.17%, 20.7%
- impact 0.01: -2.046%, +1.70%, 15.4%
- impact 0.1: -6.669%, +6.32%, 4.9%

The fixed and range models add 10-20 bps to a trade that already loses after fees, so they do not
change the verdict. The impact model does: many of these pairs trade only a few hundred dollars per
15m bar, so even a $1000 paper order is large relative to the bar, and the cost is dominated by
thin low-cap bars. The impact coefficients here are illustrative, not calibrated; calibrate against
paper fills (or the order-book replay) before using them to size a position or reject a pair.
