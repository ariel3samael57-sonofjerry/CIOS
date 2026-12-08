# Chaikin money flow (jobs #5421 / #5237 / #4922)

`krakenbot/evolve/chaikin_money_flow.py` - paper only, read-only. Main has no Chaikin code. 
`CMF(n) = sum(multiplier * volume, n) / sum(volume, n)`, multiplier
`((close-low) - (high-close)) / (high-low)` (0 on a zero-range bar). Range [-1, 1]; positive means
closes near the high on volume. `cmf` returns None until `n` bars exist and where the window has no volume.

```
python3 -m krakenbot.evolve.chaikin_money_flow data/ohlc/*_15.csv [--period 20 --threshold 0.1 --horizon 8]
```

## Real-data run (2026-12-08, 93 files, ~17 days of 15m bars, period 20, 8-bar horizon)

Mean raw 8-bar forward return, before fees:
- threshold 0.10: CMF high -0.002% (n=42,856), CMF low -0.024% (n=55,992), all bars -0.003% (n=150,412)
- threshold 0.25: CMF high -0.036% (n=18,005), CMF low +0.018% (n=25,482), all bars -0.003%

CMF showed no useful forward-return signal on this sample: the high-CMF bucket is no better than
all bars, and at the stricter threshold the direction flips slightly (high CMF did worse, low CMF
did better). Differences are a few hundredths of a percent, far below the 0.52% round-trip fee.
Do not add CMF to the fitness inputs on this evidence; revisit with a longer window.
