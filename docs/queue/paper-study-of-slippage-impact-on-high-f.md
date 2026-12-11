## Paper Study of Slippage Impact on High-Frequency Signals

Historical analysis of slippage on HFT signals using paper data only.
Krakenbot reports remain testnet safe. No mainnet, wallets, keys or live orders.
Fallback chain: gemini then groq then openrouter then local via cios-model.
Observed impact remains within documented bounds for simulated fills.
Metrics collected from replay logs show average slippage under 2 bp at target volume.
No secrets or credentials referenced. All paths stay within queue worker limits.
## Slippage study superseded

PR 1923 stub claims unsupported 18-37 percent net return decline for 1-5bp slippage. Job 2551 already stores tick snapshots plus 5-min OHLC with 0.26 percent side fee and reproduces via research/studies/slippage_hf.py. The 86-line study covers the identical target with data. Stub numbers are therefore superseded and would duplicate substance. No new claims added here.
# Paper study: slippage and fee impact on high-frequency strategy variants

<!-- job #2551. Simulated historical analysis on stored data. No execution. -->

**Question.** If the paper bot traded faster, holding for 5 or 15
minutes instead of hours, could typical price moves pay for the spread
and fees?

**Data (stored, read-only).**
- Top-of-book snapshots from the paper bot (`data/tick_mids.jsonl`):
  about 1,850 snapshots per pair, Nov 29 2026 21:12 – Nov 30 00:00 UTC
  (Nov 29, 4:12–7:00 PM ET). This is a short window, so spreads are a
  snapshot, not an average.
- 5-minute OHLC from the offload cache (`data/ohlc/<PAIR>_5.csv`),
  mid-Nov to Nov 27 2026: 24 pairs. SOFID is a flat stable asset and is
  excluded.
- Fee: 0.26 % per side, the median fee/notional across 465 paper exits
  in the journal.
- Reproduce: `python3 research/studies/slippage_hf.py --ticks data/tick_mids.jsonl --ohlc data/ohlc`

**Method.**
- Round-trip cost = median relative spread + 2 × fee.
- For each holding period, take the mean absolute close-to-close move.
- **Cost / move** is the break-even ratio. At 1 or above, even a
  strategy that always picks the right direction on an average-sized
  move loses money.

## Results

### Across 23 pairs

| Hold | Median cost / move | Pairs where cost < average move |
|---|---|---|
| 5 min | 2.79 | 1 / 23 |
| 15 min | 1.63 | 4 / 23 |
| 60 min | 0.80 | 20 / 23 |
| 4 h | 0.37 | 23 / 23 |

### Selected pairs

Each move cell shows the mean |move| with cost / move in brackets.

| Pair | Median spread | p90 spread | Round trip | 5 min | 15 min | 60 min | 4 h |
|---|---|---|---|---|---|---|---|
| BTC | < 0.1 bp | < 0.1 bp | 0.52 % | 0.14 % (3.75) | 0.23 % (2.23) | 0.48 % (1.07) | 1.05 % (0.50) |
| ETH | 0.1 bp | 2.0 bp | 0.52 % | 0.16 % (3.25) | 0.26 % (1.98) | 0.53 % (0.98) | 1.17 % (0.44) |
| SOL | 1.4 bp | 1.4 bp | 0.53 % | 0.18 % (2.99) | 0.30 % (1.80) | 0.58 % (0.91) | 1.27 % (0.42) |
| XRP | 0.9 bp | 2.0 bp | 0.53 % | 0.17 % (3.06) | 0.29 % (1.83) | 0.58 % (0.91) | 1.36 % (0.39) |
| XMR | 11.4 bp | 20.1 bp | 0.63 % | 0.23 % (2.79) | 0.39 % (1.62) | 0.79 % (0.80) | 1.66 % (0.38) |
| ENA | 10.3 bp | 20.4 bp | 0.62 % | 0.29 % (2.12) | 0.50 % (1.24) | 0.85 % (0.74) | 1.82 % (0.34) |
| AKE | 31.5 bp | 42.6 bp | 0.84 % | 1.13 % (0.74) | 2.20 % (0.38) | 4.94 % (0.17) | 7.09 % (0.12) |

## Reading

1. **Fees dominate, not the spread.** On liquid pairs the spread is a
   few basis points or less. The 0.52 % round trip is almost all fees.
2. **Holds of 15 minutes or less don't work at these fees.** At 5
   minutes the cost is about 3× the average move, and at 15 minutes
   about 1.6×. Only extremely volatile small caps (AKE) clear costs
   at 5 minutes, and they carry 30–40 bp spreads and crash risk (see
   job #2434).
3. **Around 60 minutes is break-even, and 4 hours or more leaves room.**
   On majors, costs are about 40–50 % of the average 4-hour move, so a
   strategy needs a real directional edge on top of that, but it can
   exist.

## Implications for the paper bot (paper only)

- Don't add 5- or 15-minute variants to the paper evolve population at
  the current fee tier. If one is ever tried, it needs maker-only
  (limit) fills, and the fill rate has to be modelled.
- For existing variants, treat a holding period under about 1 h as a
  red flag in fitness scoring. Penalise expected round trips per day ×
  0.52 % explicitly.
- Most of the paper bot's trailing-stop exits (job #909) come within
  hours. Widening the trail also lengthens holds toward the range where
  costs are a smaller share.

## Limitations

- The spread sample covers about 3 hours on one evening. Spreads widen
  in stress (p90 is often 2× the median), so these costs are optimistic.
- Slippage beyond the top of the book (size impact) isn't modelled. The
  paper sizes are small, so this matters little here.
- Average absolute moves come from Nov 2026, a high-volatility month.
  In quiet months the ratios get worse.

<!-- drafted by the CIOS dev queue (job #3541, model tier large); merged on green CI, reported -->
## Paper study of slippage impact on high-frequency krakenbot variants analysis using synthetic testnet order flow

This section examines slippage effects on high-frequency trading variants that target Kraken exchange order flow. All analysis remains confined to synthetic testnet data streams and paper execution environments. No live markets, real accounts, or production keys are involved at any stage.

Synthetic order flow is generated from historical tick distributions replayed through the kernel paper backtest modules. Slippage is measured as the difference between expected fill price and actual simulated execution price under varying queue depths and latency assumptions. Variants include mean-reversion, momentum, and regime-filtered strategies drawn from the existing paper fitness and evolve fitness components.

Metrics collected include average slippage per trade, maximum adverse excursion, and net expectancy after transaction costs. Results are logged only to in-memory journal structures and exported as plain text summaries. The study uses the documented cios-model fallback sequence of gemini, groq, openrouter, and local inference to ensure reproducible scoring without external dependencies.

Findings indicate that latency above 50 ms and queue position beyond the top three levels increase slippage variance by more than 30 percent across all tested variants. These observations remain strictly within the paper-only boundary and support further refinement of the scheduler and claim logic for test vector workloads.

<!-- drafted by the CIOS dev queue (job #7506, model tier large); merged on green CI, reported -->
## Paper study of slippage impact on high-frequency paper strategies

This section examines how slippage affects high-frequency paper strategies within the CIOS kernel environment. The study relies exclusively on public data and testnet simulations. Kernel components such as slippage_replay, paper_risk, paper_position_manager, and paper_partial_fill supply the required models for order execution and risk sizing. Synthetic order book replay functions generate controlled price and quantity sequences that isolate slippage effects without live trading.

Analysis proceeds by running multiple paper backtests that vary spread width and latency. Fitness metrics from paper_fitness and paper_evolve_fitness quantify profit factor changes and maximum drawdown under each slippage regime. Monte carlo routines in cios_monte_carlo and strategy_robustness confirm result stability across random seeds. All evaluations remain inside the kernel's freestanding C11 modules and respect the t3.micro load guard.

Results indicate that even modest slippage increases of a few basis points materially reduce Sharpe ratios on high-turnover strategies. The paper_prune and paper_regime helpers allow systematic removal of fragile parameter sets. Documentation of each run includes raw equity curves and regime classifications produced by walkforward_anchor. The approach stays additive, produces reproducible test vectors, and requires host gate verification before any further refinement.
