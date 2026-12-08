# Walk-forward parameter stability, paper SMA candidates (jobs #3501 / #3648)

Paper only. `krakenbot/evolve/wf_stability.py` cuts each cached Kraken 15m OHLC series
into 4 contiguous folds, scores 9 SMA-crossover parameter pairs (fast 5/10/20 x slow
30/50/100) per fold by net compounded long-only return (0.26 % fee per side), and
measures how much the fold rankings agree. Read-only on `~/cios/data/ohlc/*_15.csv`.

Run: `python3 -m krakenbot.evolve.wf_stability ~/cios/data/ohlc/*_15.csv --summary-only`
Tests: `tests/krakenbot-wf-stability.sh` (11 tests).

## Result (2026-12-08, 82 files scored, 11 too short)

| metric | mean over files | chance level |
|---|---|---|
| modal share (folds agreeing on the best pair) | 0.451 | 1.0 = fully stable, 0.25 = every fold different |
| mean pairwise Spearman rank correlation of folds | 0.151 | 0 |
| best pair of one fold ranks in top half of another | 0.625 | 0.5 |

## Reading it

The best parameter pair in one period is only weakly informative about the next:
rank correlation 0.15 and a top-half hit rate of 62.5 % against 50 % by luck. There is
some persistence (the slower pairs tend to lose less after fees), but picking a pair
from one fold's winner would be close to noise. The window is about 17 days, so each
fold is only a few days; treat the numbers as a demonstration of the tool and re-run
on longer history before using it to choose evolve parameters.
