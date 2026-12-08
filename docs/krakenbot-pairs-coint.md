# Pairs trading with a cointegration screen (jobs #4773 / #5239 / #5880)

`krakenbot/evolve/pairs_coint.py` - paper only, read-only on cached Kraken OHLC CSVs. On aligned log
prices: OLS hedge ratio on a formation window, Dickey-Fuller t-stat of the spread (approximate
Engle-Granger 5% critical value -3.34, a screen not an exact test), AR(1) half-life, then z-score trading on
the later window using only formation mean/std (enter |z| >= 2, exit |z| <= 0.5, stop |z| >= 4, no
re-entry after a stop until |z| < 2). Return per trade = spread change minus 4 fills at 0.26%, divided
by gross notional `1 + |beta|`. Shorting is simulated (paper only; spot cannot short).

```
python3 -m krakenbot.evolve.pairs_coint data/ohlc/*_15.csv [--split 0.5]
```

## Real-data run (2026-12-08, 45 aligned Kraken pairs, 15m, first half formation / second half trading)

- 990 pairs tested; 153 passed the screen in-sample versus about 50 expected by chance.
- Only 30 of those 153 (20%) still passed out-of-sample with the formation hedge ratio.
- Median half-life of screened spreads: 22 bars (about 5.6 hours).
- 509 trades on the trading half: mean -0.56%, median -0.51%, win rate 37.1% per trade (of gross notional).

In-sample cointegration mostly did not persist, and the traded spreads lost after fees. The
screen has more survivors than chance but fewer than half of them hold up, which is what
multiple-testing noise on 990 pairs looks like. 17 days is far too short to establish a long-run
relationship; use longer history and a rolling hedge ratio before drawing a conclusion.
