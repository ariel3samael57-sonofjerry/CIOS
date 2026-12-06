# Paper study: BTC perpetual funding-rate skew, 2026-Q2

<!-- job #2383. Paper only: public market data, no keys, no orders. -->

**Question.** In Q2 2026 (Apr 1 – Jun 30), how was BTC perpetual funding
distributed (level, sign, skew), and did the funding level say anything
about the next 1–3 days of spot BTC returns?

**Data (public, read-only).**
- Kraken Futures hourly funding for `PF_XBTUSD`
  (`/derivatives/api/v4/historicalfundingrates`), field
  `relativeFundingRate` (fraction per hour). 2,183 hourly rows in range.
- Kraken spot daily OHLC for `XBTUSD` (`/0/public/OHLC?interval=1440`),
  daily closes in UTC. 91 days.
- Reproduce: `python3 research/studies/funding_skew.py --start 2026-04-01 --end 2026-07-01`
  (fetched 2026-12-06).

## Results

### Funding distribution (hourly, relative)

| Statistic | Value |
|---|---|
| Mean | −1.02e-6 / h (≈ −0.90 % annualised) |
| Median | −0.81e-6 / h |
| Std dev | 7.06e-6 / h |
| Skewness | −0.13 (close to symmetric) |
| Min / Max | −3.34e-5 / +2.43e-5 |
| Hours with positive funding | 43.3 % |
| Longest positive / negative streak | 52 h / 94 h |
| Quintile edges | −5.75e-6, −2.27e-6, +0.47e-6, +3.78e-6 |

Q2 funding was **slightly negative on average**: shorts paid longs a bit
more often than the reverse (56.7 % of hours). The skew was mild and
negative, so there were no long stretches of crowded-long funding. The
biggest negative prints (−3.3e-5/h, about −29 % annualised) were larger
than the biggest positive ones.

Spot BTC fell from 68,098.5 to 58,531.9 over the quarter (log return
−15.1 %).

### Funding level vs forward spot returns

Daily mean funding, split into terciles, against the forward log return
from that day's close:

| Horizon | Pearson r | Low tercile | Mid | High tercile |
|---|---|---|---|---|
| 1 day (n=91) | −0.09 | −0.12 % (54.8 % up) | +0.37 % (53.3 % up) | −0.67 % (36.7 % up) |
| 3 days (n=91) | −0.16 | +0.55 % (61.3 % up) | +0.08 % (50.0 % up) | −1.58 % (36.7 % up) |

Tercile edges (daily mean funding): −2.94e-6 and +0.66e-6.

## Reading

- The direction fits the usual contrarian story. Days with the highest
  funding (longs paying) were followed by the weakest 1–3 day returns,
  and only about 37 % of them closed higher. The lowest-funding days
  did best over 3 days.
- **This is not statistically strong.** r = −0.16 on n = 91 gives
  t ≈ −1.6 (p ≈ 0.12), and the 3-day windows overlap, which makes the
  real sample even smaller. The quarter was also one long downtrend, so
  the "high-funding" days mostly sat in that downtrend.
- Funding in Q2 was small (well under 1 bp/h). Carry was not a material
  cost or income for anyone holding perps in this quarter.

## Implications for paper research (no live changes)

1. Funding works as a **weak sentiment feature** at most. A gate such as
   "skip new longs when daily funding is in the top tercile" is worth a
   paper backtest across several quarters before anyone trusts it.
2. Any such feature has to be tested out of sample. Q4 2026 looks very
   different (funding positive 87 % of hours; see job #2412's study).
3. The krakenbot paper bot trades spot, so funding never hits its P&L
   directly. Its only possible value is as a signal.

## Limitations

- One quarter and one venue (Kraken Futures). Funding on other venues
  can differ.
- UTC daily closes. Funding is averaged per UTC day, which blurs
  intraday timing.
- No transaction costs are modelled. This is descriptive, not a strategy.
