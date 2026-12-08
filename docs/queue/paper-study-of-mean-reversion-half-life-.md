# Paper study of mean-reversion half-life on altcoin pairs (job #6128)

Tool: `krakenbot/evolve/half_life_study.py` (paper only, read-only on cached Kraken 15m OHLC CSVs).
Method: AR(1) fit on log price over the first half of each pair's history gives a half-life in bars
(`-ln 2 / ln phi`, defined only for 0 < phi < 1). The second half is then checked for lag-1 return
autocorrelation; mean reversion would show negative values that are more negative for short half-lives.

```
python3 -m krakenbot.evolve.half_life_study data/ohlc/*_15.csv [--split 0.5 --short-bars 100]
```

## Real-data result (2026-12-08, 94 Kraken pairs, about 17 days of 15m bars)

- 89 of 94 pairs had a defined formation half-life; median 71.5 bars (about 18 hours).
- Short half-life (<= 100 bars): 56 pairs, mean next-window autocorrelation -0.0171.
- Others: 38 pairs, mean -0.0166. With a 300-bar cutoff: 77 pairs -0.0144 versus 17 pairs -0.0283.
- All pairs: -0.0169.

Short formation half-lives did not predict stronger reversion later (-0.0171 vs -0.0166 at the default cutoff;
the 300-bar cutoff points the other way). The small negative autocorrelation is common to all pairs, as expected from
bid-ask bounce in 15m closes, not tradable mean reversion. An AR(1) slope on a near random walk is biased below 1 in
short windows, so short half-lives here partly reflect estimation bias. Seventeen days is too short to conclude anything
about longer mean-reversion horizons.
