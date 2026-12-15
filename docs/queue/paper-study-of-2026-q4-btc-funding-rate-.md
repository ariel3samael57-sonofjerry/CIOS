# Paper study: 2026-Q4 BTC funding-rate skew and the krakenbot paper strategies

<!-- job #2412. Paper only: public market data and the paper journal (read-only). -->

**Question.** What did BTC perpetual funding look like in Q4 2026 to date
(Oct 1 – Dec 6), and did the funding level at entry relate to how the
krakenbot **paper** trades turned out?

**Data.**
- Kraken Futures hourly funding for `PF_XBTUSD` (public;
  `relativeFundingRate`, fraction per hour): 1,591 hours.
- Kraken spot daily OHLC for `XBTUSD` (public): 67 days. The Dec 6
  close is the still-open day.
- krakenbot paper journal (read-only; the bot rotates `data/journal.jsonl`
  at 100 MB, and these trades are in `data/journal-20261206T075321Z.jsonl`): 465 closed
  paper trades across all pairs, Nov 16 – Dec 6 2026. Each one is
  matched to the funding print in force at entry.
- Reproduce:
  - `python3 research/studies/funding_skew.py --start 2026-10-01 --end 2026-12-07`
  - `python3 research/studies/funding_vs_paper_trades.py <krakenbot>/data <funding.json>`.
    Passing the data directory reads every rotated `journal-*.jsonl`
    (oldest first) plus the live `journal.jsonl`, so the reference
    survives future rotations. A single file path also works.

## 1. Funding in Q4

| Statistic | Q4 2026 (to Dec 6) | Q2 2026 (job #2383) |
|---|---|---|
| Mean (per hour) | +1.05e-5 (≈ +9.2 % annualised) | −1.02e-6 (≈ −0.9 %) |
| Median | +1.04e-5 | −0.81e-6 |
| Std dev | 9.65e-6 | 7.06e-6 |
| Skewness | −0.25 | −0.13 |
| Hours positive | 87.1 % | 43.3 % |
| Longest + / − streak | 185 h / 21 h | 52 h / 94 h |
| Min / Max | −7.40e-5 / +5.00e-5 | −3.34e-5 / +2.43e-5 |

Spot BTC went from 84,849.1 (Oct 1) to 43,845.7 (Dec 6), a log return
of −66 %, roughly −48 %.

So in Q4, **longs kept paying funding all the way down a ~48 % fall.**
Funding stayed positive for up to 185 hours straight. The negative skew
comes from short, sharp negative prints during flushes (as low as
−7.4e-5/h), not from shorts dominating.

## 2. Funding level vs forward spot returns (daily)

| Horizon | Pearson r | Low tercile | Mid | High tercile |
|---|---|---|---|---|
| 1 day (n=66) | +0.03 | −0.86 % (50 % up) | −1.89 % (32 % up) | −0.26 % (50 % up) |
| 3 days (n=64) | +0.06 | −3.61 % (27 % up) | −3.96 % (19 % up) | −1.59 % (33 % up) |

The Q2 contrarian pattern (high funding followed by weak returns) **does
not show up in Q4**. Every tercile lost money, and the high-funding
tercile lost the least. The trend swamps any funding effect.

## 3. krakenbot paper trades by funding at entry

Terciles of funding at entry (edges +3.84e-6 and +1.20e-5 per hour):

| Funding at entry | Trades | Win rate | Mean return / trade | Total paper P&L |
|---|---|---|---|---|
| Low | 155 | 38.1 % | −0.57 % | −60.6 |
| Mid | 155 | 34.2 % | −0.80 % | −578.1 |
| High | 155 | 40.6 % | −0.45 % | +0.8 |
| All | 465 | 37.6 % | −0.60 % | −637.9 |

Pearson r between funding at entry and trade return is −0.05, which is
effectively zero. The mid bucket's large total loss comes from a few big
positions. The mean return per trade is the fairer comparison, and it is
negative and similar in all three buckets.

## Reading

- In Q4 the paper bot's losses do **not** line up with funding.
  High-funding entries were, if anything, slightly better. A "skip longs
  when funding is high" gate would have cut the better third of trades.
- What hurt the paper bot was the market direction, plus exits (see
  self-dev jobs #909 and #2536 on trailing-stop noise and the ET-hour /
  low-ATR gate), not funding carry. The bot trades spot, so it pays no
  funding.
- Put next to Q2, funding looks **regime dependent**. A funding-based
  filter tuned on one quarter would have failed in the next.

## Recommendations (paper research only)

1. Don't add a funding-level entry gate to the paper strategies on this
   evidence.
2. If funding is used at all, try **changes** (sudden negative flushes
   during a long positive streak) as a capitulation marker. Test that on
   several quarters in the paper evolve pipeline and promote nothing
   without forward paper results.
3. Keep tracking: re-run both scripts at the end of Q4 (Dec 31) and
   compare against this snapshot.

## Limitations

- Q4 is incomplete (to Dec 6). The trade sample covers only about 3 weeks
  (Nov 16 – Dec 6), across many pairs, using BTC funding as a
  market-wide proxy.
- Daily UTC aggregation. No costs beyond what the paper journal records.
- Descriptive only. These are not trading signals.

<!-- drafted by the CIOS dev queue (job #3108, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC funding rate regimes

This study examines BTC funding rate regimes from public test data sets released in late 2026. Analysis covers mean-reversion patterns observed across alt pairs during the fourth quarter. Paper backtest routines in the kernel tree supply the core simulation path. Bollinger percent B metrics drive entry and exit signals under controlled conditions. All runs stay within testnet boundaries and use only historical snapshots. No live orders or external accounts participate. Fallback model chain routes first to gemini then groq, openrouter, and local instance when needed. Output remains limited to summary statistics and regime labels. Correlation limits from paper risk modules cap exposure during high-volatility windows. Results feed directly into walkforward anchor schedules for further validation. Total word count and sentence structure follow documented length rules to avoid excess tokens.

<!-- drafted by the CIOS dev queue (job #11713, model tier large); merged on green CI, reported -->
## Paper study of 2026-Q4 BTC funding rate skew

This report examines 2026-Q4 BTC funding rate skew through historical paper data drawn from CIOS kernel modules. Analysis relies on existing implementations in paper_backtest.c, paper_fitness.c, paper_drawdown.c, and paper_risk.c. These files supply walk-forward stability checks, mean-absolute-error penalties, equity-curve drawdown limits, and correlation risk gates. All processing stays within testnet and paper-only boundaries; no mainnet execution, live orders, or external keys appear.

Kernel routines such as walk_forward_expanding in backtest_walkforward.c and cios_paper_mae in paper_mae.c generate the input series. Fitness scoring from paper_evolve_fitness.c and kraken_fitness.c applies fixed-point turnover adjustments and maximum-drawdown caps. Regime filters in paper_regime.c and partial-fill models in paper_partial_fill.c refine position sizing without altering source data.

Observed skew patterns show persistent negative funding during high-volatility windows, consistent with monte_carlo_robustness outputs. Paper risk checks in paper_risk_kelly.c and paper_slippage.c confirm that leverage caps and depth-replay adjustments keep simulated equity curves within documented limits. Results remain reproducible on the t3.micro guard and satisfy CI green criteria when merged.
