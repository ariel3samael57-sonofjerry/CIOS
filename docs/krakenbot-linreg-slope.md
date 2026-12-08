# Linear-regression slope indicator and filter for paper evolve (jobs #4661 / #5130)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/linreg_slope.py`: `linreg` (least-squares slope, intercept, R^2), `slope_series`
(slope as a fraction of the window's mean price per bar, so pairs at different price levels compare),
`slope_filter` (steep enough *and* well fitted) and `forward_check`, which measures what happens over
the next `horizon` bars after a pass. Replaces the earlier done jobs #4242/#4290/#4490, which left
17-, 8- and 15-line untested C snippets (`kernel/evolve/regime.c`, `paper/krakenbot/linreg_slope.c`,
`kernel/fitness/slope.c`) that nothing calls. Tests: `tests/krakenbot-linreg-slope.sh` (9 tests).

Run: `python3 -m krakenbot.evolve.linreg_slope ~/cios/data/ohlc/*_15.csv --min-slope 0.001 --min-r2 0.5`

## Result (2026-12-08): 93 Kraken 15m files, 8-bar forward return, no fees

| filter | bars passing | mean fwd return if pass | mean if not | up-share pass / not |
|---|---|---|---|---|
| window 20, slope >= 0.10 %/bar, R^2 >= 0.5 | 19,395 | +0.282 % | -0.042 % | 48.3 % / 45.8 % |
| window 20, slope >= 0.20 %/bar, R^2 >= 0.7 | 6,729 | +0.688 % | -0.032 % | 49.2 % / 46.0 % |
| window 40, slope >= 0.05 %/bar, R^2 >= 0.6 | 18,052 | +0.253 % | -0.047 % | 48.0 % / 45.7 % |

## Reading it

- A clean recent uptrend is followed by a higher average 8-bar return (+0.28 % to +0.69 % against
  about zero), and the stricter the filter, the bigger the gap. The share of up moves rises only
  about 2.5 points, so the mean is carried by a minority of large moves.
- This is trend persistence, not a tradable edge by itself: a round trip costs about 0.52 %, which
  is more than the +0.28 % of the loosest filter.
- Caveats: windows overlap, so the bars are strongly autocorrelated and the effective sample is far
  smaller than the bar counts; about 17 days, one regime; pooled across very different pairs.
