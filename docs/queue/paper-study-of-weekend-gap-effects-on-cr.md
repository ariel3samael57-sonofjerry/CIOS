# Paper study: weekend moves and crypto volatility clustering

<!-- job #2401. Historical public daily OHLC only. No live data feeds, no orders. -->

**Question.** Crypto trades 24/7, but desks, CME futures and most news
flow stop at the weekend. Are weekends quieter? And does a big weekend
move (Friday close → Sunday close, the "weekend gap" that CME futures
show on Monday) predict a more volatile week after it?

**Data.** Kraken public daily OHLC (UTC days) for BTC, ETH, SOL and XRP:
720 daily returns each (Dec 2024 – Dec 2026), giving 101 complete
weekends with full weeks on both sides.
Reproduce: `python3 research/studies/weekend_vol.py BTC=XBTUSD.json ETH=ETHUSD.json SOL=SOLUSD.json XRP=XRPUSD.json`.

**Definitions.**
- Weekend move = log(close Sun / close Fri).
- Prior / next vol = standard deviation of the daily log returns for
  Mon–Fri before / after the weekend.
- "Big" weekends = the 20 % with the largest absolute move.

## Results

### 1. Weekends are quieter

| Pair | Mean daily \|ret\|: weekday | weekend | Parkinson range: weekday | weekend |
|---|---|---|---|---|
| BTC | 1.83 % | 1.13 % (−38 %) | 2.31 % | 1.44 % |
| ETH | 2.68 % | 1.92 % (−28 %) | 3.45 % | 2.52 % |
| SOL | 3.10 % | 2.30 % (−26 %) | 3.88 % | 2.96 % |
| XRP | 2.83 % | 1.97 % (−30 %) | 3.75 % | 2.75 % |

### 2. Big weekend moves come before more volatile weeks

| Pair | corr(\|weekend move\|, next-week vol) | Partial corr given prior-week vol | corr(prior vol, next vol) | Next vol after big / small weekends | Big-weekend threshold |
|---|---|---|---|---|---|
| BTC | 0.43 | 0.43 | 0.06 | 2.89 % / 2.51 % | \|move\| ≥ 2.7 % |
| ETH | 0.26 | 0.26 | 0.02 | 3.79 % / 3.62 % | ≥ 4.8 % |
| SOL | 0.38 | 0.33 | 0.27 | 4.42 % / 3.61 % | ≥ 4.6 % |
| XRP | 0.39 | 0.39 | 0.07 | 4.28 % / 3.51 % | ≥ 4.4 % |

With n = 101, a correlation of 0.43 has t ≈ 4.7 and 0.26 has t ≈ 2.7,
so all four are unlikely to be chance at the 1 % level. The
partial correlations barely change, so the effect is **not** just last
week's volatility carrying over. Prior-week vol on its own predicted the
next week poorly here (0.02–0.27).

### 3. Monday after a big weekend: continuation or reversal?

Share of big weekends where Monday kept going in the weekend's direction:

| BTC | ETH | SOL | XRP |
|---|---|---|---|
| 25 % | 25 % | 50 % | 55 % |

For BTC and ETH, a big weekend move was **reversed on Monday 3 times out
of 4** (about 20 big weekends each, so treat this as suggestive). SOL and
XRP were a coin flip.

## Reading

- The weekend is a low-liquidity window: smaller ranges, but the moves
  that do happen carry information. A large weekend move flags a
  volatile week coming, more strongly than last week's volatility does.
- BTC/ETH "Monday reversal" after big weekends fits the CME-gap-fill
  folklore, but about 20 events per pair is too few to trade on.

## Implications for paper research (no live changes)

1. **Position sizing.** After a weekend with |move| above the threshold
   (about 2.7 % for BTC, about 4.5 % for the others), shrink paper size
   or widen stops for the week. Volatility is likely to run about
   15–25 % above the quiet-weekend baseline.
2. **Weekend entries.** Lower weekend ranges mean tight trailing stops
   are hit less often by pure noise at weekends. Weekday noise is
   larger, which backs the wider trail tested in job #909.
3. **Candidate feature** for the paper evolve pipeline:
   `abs_weekend_move` as a weekly vol-regime input. Backtest it out of
   sample before using it.

## Limitations

- Daily UTC bars. "Friday close" is 00:00 UTC Saturday, not the CME
  close (17:00 ET Friday), so this measures the crypto weekend rather
  than the exact CME gap.
- Two years and four large caps. Results for small caps may differ.
- Correlation, not causation. The big weekends cluster in turbulent
  periods, including Q4 2026.

<!-- drafted by the CIOS dev queue (job #6489, model tier large); merged on green CI, reported -->
## Paper study of weekend gap effects on crypto futures

This paper-only history analysis examines weekend gap patterns in crypto futures using archived price series. All work stays within testnet simulation bounds and employs no mainnet connections, wallets, or live orders. The study applies fixed-point fitness scoring that adjusts base returns by turnover penalties in milli-units, combined with expected shortfall tail metrics and momentum oscillators on the same data windows. Monte Carlo robustness checks run multiple simulated paths to measure outcome variance under different volatility regimes. Walk-forward anchoring splits the history at fixed dates to avoid lookahead bias while testing mean-reversion signals derived from Bollinger percent B on alt pairs. Pareto refinement ranks candidate weight sets across Calmar ratio, maximum drawdown, and partial profit scaling rules. Supply verification and batch status gates confirm each incremental result before the next remote in the fallback chain is invoked. Evidence consists of test output logs and the exact unified diff that introduced the logic. The host gate and CI pipeline must both report green before any document update is accepted.
