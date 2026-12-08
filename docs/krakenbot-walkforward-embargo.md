# Walk-forward embargo harness for paper evolve (jobs #4668 / #5713)

Paper only. Read-only on cached OHLC; no live path touched.

`krakenbot/evolve/walkforward_embargo.py`: `embargo_splits` builds anchored (expanding-train) walk-forward
folds where each fold's train data ends `embargo` bars before its test block starts; `assert_no_leak`
checks any list of splits for that property; `oos_report` picks the best SMA pair on each fold's train data
and scores it out-of-sample with no gap and with the gap. Replaces the earlier done job #4554, which left a
4-line no-op (`src/paper/walkforward_embargo.c`, body is `(void)embargo_bars;`). Tests:
`tests/krakenbot-walkforward-embargo.sh` (10 tests).

Run: `python3 -m krakenbot.evolve.walkforward_embargo ~/cios/data/ohlc/*_15.csv --embargo 96`

## Result (2026-12-08): 4 anchored folds, last 40 % of each file as test, SMA grid of 9 pairs, 0.26 % fee

| embargo | files | folds | mean OOS return, no gap | mean OOS return, embargo | train-best pair changes |
|---|---|---|---|---|---|
| 96 bars (1 day) | 93 | 372 | -1.07 % | -1.21 % | 22.6 % of folds |
| 288 bars (3 days) | 92 | 368 | -1.08 % | -1.21 % | 39.9 % of folds |

## Reading it

- With the gap, the training data ends earlier, and in 23 % (1 day) to 40 % (3 days) of folds that
  changes which SMA pair looks best. The out-of-sample mean moves by only about 0.13 points, well below
  the spread between files, so on this data the embargo does not change the conclusion; what it changes is
  the parameter choice.
- Both columns are negative: a plain SMA crossover loses on this window whichever pair is chosen.
- Because this harness trains and tests each fold on separate slices, no trade straddles the boundary here;
  the embargo matters more for models whose features or labels look across the boundary, and the splitter is
  there to enforce the gap for them.
- Caveats: about 17 days of data, one regime; 92 files at a 288-bar embargo (one too short).
