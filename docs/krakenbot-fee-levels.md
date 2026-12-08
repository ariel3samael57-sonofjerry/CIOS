# Fee-level sensitivity report (jobs #6016 / #4878 / #5181)

`krakenbot/evolve/fee_levels.py` - paper only, read-only. Replays long-only SMA 10/30 trades gross
of fees, then charges each fee level per side. `effective_fee` blends maker and taker rates by the
share of resting orders; `breakeven_fee` finds the per-side fee where mean net return is 0. Fee levels are
inputs, not a copy of any exchange schedule: check the venue's current table. The repo convention is 0.26%.

```
python3 -m krakenbot.evolve.fee_levels data/ohlc/*_15.csv
```

## Real-data run (2026-12-08, 94 files, ~17 days of 15m bars, SMA 10/30, 2,982 trades)

Gross mean per trade +0.145%. Net mean and win rate by per-side fee:
- 0.00%: +0.145%, 29.1%
- 0.10%: -0.055%, 25.8%
- 0.16%: -0.175%, 23.9%
- 0.26%: -0.375%, 21.5%
- 0.40%: -0.653%, 19.3%

Breakeven fee is 0.072% per side. The trades have a small positive gross edge, but a fee above about
7 bps per side removes it, so only a venue or rebate structure near that level could make SMA 10/30
net-positive here, and 17 days is a small sample.
