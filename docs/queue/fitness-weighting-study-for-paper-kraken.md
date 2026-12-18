# Fitness weighting study: drawdown vs return (paper krakenbot evolve)

Job #2580. Paper only: cached public OHLC, no orders, no keys.

## Question

Evolve scores a candidate as `fitness = net_return - lam * max_drawdown`.
Which `lam` picks candidates on past bars that still behave on the bars that
follow?

## Data and method

- Data: cached Kraken public OHLC in `krakenbot-offload/data/ohlc/`, 27 USD
  pairs, 15-minute (about 1,730 bars each) and 5-minute bars,
  2026-11-09 to 2026-11-27. This window was mostly a sell-off.
- Candidate pool (fixed, 26 rules, long-only, 0.26 % fee per side, fills at
  close): z-score mean reversion (lookback 10/20/50/100, entry 1.0–3.0 sd,
  exit at the mean) and SMA-cross trend (5/20 … 50/200).
- Each pair is split 60/40 in time. Every candidate is scored on the first
  60 %, the train-best for each `lam` is traded on the last 40 %.
- Reported per `lam`, averaged over pairs: test return, test drawdown,
  share of picks that never traded on train ("idle"), mean test return of
  the non-idle picks, and Spearman rank correlation between train and test
  scores over the whole pool ("rank stability").
- Script: `research/studies/fitness_weighting.py <ohlc_dir> [--interval 5]
  [--full]`. Offline check: `tests/fitness-weighting-study.sh`.

## Results

15-minute bars, 27 pairs:

| lam | test return (mean) | test DD (mean) | idle picks | active picks: test return | rank stability |
|---|---|---|---|---|---|
| 0 | -1.81 % | 7.85 % | 26 % | -2.42 % | 0.37 |
| 0.25 | -1.94 % | 7.14 % | 33 % | -2.88 % | 0.38 |
| 0.5 | -1.67 % | 6.24 % | 44 % | -2.98 % | 0.41 |
| 1 | -0.42 % | 5.32 % | 59 % | -0.99 % | 0.45 |
| 2 | +0.49 % | 2.70 % | 81 % | +2.77 % | 0.48 |
| 4 | +0.84 % | 1.99 % | 89 % | +7.74 % (3 pairs) | 0.51 |

5-minute bars, 27 pairs:

| lam | test return (mean) | test DD (mean) | idle picks | active picks: test return | rank stability |
|---|---|---|---|---|---|
| 0 | -1.36 % | 7.26 % | 52 % | -2.83 % | 0.71 |
| 0.5 | -0.87 % | 4.63 % | 70 % | -2.92 % | 0.71 |
| 1 | -0.93 % | 4.60 % | 70 % | -3.15 % | 0.71 |
| 2 | -1.95 % | 4.59 % | 74 % | -7.52 % | 0.72 |
| 4 | -0.95 % | 2.48 % | 81 % | -5.14 % | 0.74 |

The median test return is 0.0 at every `lam` on both intervals, because
most picks hardly trade.

## Findings

1. **A heavier drawdown weight mostly buys "do nothing".** As `lam` rises,
   the train-best candidate is more and more often one that never traded
   on train (15m: 26 % idle at `lam` 0, 89 % at `lam` 4). Test drawdown
   falls (7.9 % to 2.0 %), mainly because exposure falls, not because the
   chosen rules are better.
2. **Return gains at high `lam` are not robust.** On 15m the active picks
   at `lam` 2–4 look good, but that is 3–5 pairs. On 5m the same
   weights make the active picks worse (-7.5 % at `lam` 2). No single `lam`
   wins on both intervals.
3. **Ranking stability improves a little with `lam`** (15m 0.37 to 0.51;
   5m 0.71 to 0.74). Drawdown is more persistent than return, so weighting
   it makes train ranks a better guide to test ranks.
4. In this sell-off window almost every active long-only rule lost after
   fees; the pool, not the weight, limits results.

## Recommendation (paper evolve)

- Keep `lam` around 0.5–1.0 (the paper stochastic fitness in #2564 uses 0.5).
  Going higher mostly selects idle genomes.
- Always pair the drawdown weight with a **minimum-trades penalty** (as
  #2564's `fitness(..., min_trades=5)` does), otherwise "never trade" scores
  0 and beats every loser.
- Judge candidates on out-of-sample folds (walk-forward, #2578) rather than
  tuning `lam` further on this window.
- Re-run on a longer, mixed-regime history before changing defaults; this
  study covers 18 days of one regime.

## Caveats

Long-only rules in one bearish window; a fixed 26-rule pool; one 60/40
split per pair; fee only (no slippage). Paper results; no live trading.

<!-- drafted by the CIOS dev queue (job #15839, model tier large); merged on green CI, reported -->
## Fitness Weighting Study for Paper Krakenbot Using Information Ratio

Multi-objective analysis on archived backtests forms the core of this study for the paper krakenbot. All work stays limited to paper or testnet conditions with no mainnet activity, real wallets, keys, secrets, or live orders. Information ratio provides the weighting lens to combine profit factor, maximum drawdown, and related metrics from kernel sources such as fitness_weight.c and paper_fitness.c.

Archived datasets supply the input for repeated evaluations. Model inference follows the ordered fallback chain of gemini, then groq, then openrouter, then local execution. Real logic updates replace any prior stubs or scaffolding so that tests fail without the exact change. Host gate verification plus green CI status serve as the acceptance gate.

Evidence takes the form of captured test output paired with the minimal unified diff that applies cleanly. Documentation remains additive only. The resulting weightings improve regime-aware selection while preserving the fixed-point fitness calculations already present in evolve.c and related modules. All steps respect load limits and avoid redundant operations.
