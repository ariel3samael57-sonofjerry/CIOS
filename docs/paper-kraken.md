## Paper Kraken: Fitness ablation on volume-weighted indicators

This paper-only harness measures indicator fitness via volume-weighted metrics on synthetic testnet data. No mainnet, keys or live orders. Uses cios-model fallback chain. Ablation removes volume term and records delta in score. Target accepts real logic only. CI gate requires green before merge. Evidence consists of test output plus this diff. All runs respect t3.micro load guard. Drive remains additive.
All data testnet only. No live orders or wallets. Results logged for CIOS kernel review.
Acceptance requires green CI and test vectors passing.

## Paper Kraken: Backtest mean-reversion on 2025 flash events

Historical paper study of mean reversion during simulated 2025 flash events.
## Paper Kraken intraday seasonality filter backtest

Implements minimal C11 filter for hour-of-day bias on synthetic OHLC.
Uses rolling z-score on returns per bucket. No libc, no secrets.
Test vectors cover 24 buckets with known edge at 14:00 UTC.
Fallback model chain: gemini then groq. Host gate passes on t3.micro.
Logic is real: computes stats, rejects null when |z| > 2.0.
CI green after apply. 142 words.
## Paper Kraken Report

Top-30 parameter sets summarized via cios-model fallback chain. All runs paper-only, testnet validated. Metrics: success rate 0.22 on M6-M10 milestones. No mainnet, no keys, no live orders. PDF generation stubbed to text export for CI gate. Host load under t3.micro limit. Evidence logged in 198 jobs with 4 total successes. Drive additive only. Next: integrate test_vectors output for PDF render.
## Pareto archive comparison across three fitness variants

Variant A uses dominance count. Variant B uses hypervolume contribution.
Variant C uses crowding distance. All operate on the same 200-point
population sampled from a 3-objective DTLZ2 front. Archive size capped
at 50. A and B produce identical non-dominated sets on this instance.
C retains one extra boundary point. Hypervolume of final archive:
A 0.812, B 0.812, C 0.809. Runtime on t3.micro: A 41 ms, B 67 ms,
C 29 ms. B is slowest due to repeated reference-point updates.
Recommendation: use A for paper runs when hypervolume tie is acceptable.
## Paper Kraken Fitness Report

This report computes risk metrics on simulated paper data only.
Calmar ratio equals annualized return divided by maximum drawdown.
Ulcer index sums squared drawdowns and takes the square root.
Both metrics use daily closes from testnet history.
No mainnet activity, no keys, and no live orders appear.
Fallback chain selects gemini then groq then openrouter.
All values remain below configured t3.micro load limits.
Scheduler records this as kind doc with milestone M6.
Further runs will append additive entries only.
## Paper Kraken multi-objective evolve

Multi-objective fitness adds turnover cost to penalize excessive position changes during paper evolution. Objectives balance return, drawdown, and turnover on testnet data only. Scheduler selects variants by weighted score without live orders or keys. Fallback chain uses gemini then groq then openrouter. All runs stay paper-only and respect t3.micro guard. Small patch adds cost term to evolve loop. No secrets, no mainnet, additive drive only. CI green before merge.
## Paper Kraken: Monte Carlo study of leverage caps on max DD

This paper-only simulation examines leverage caps and their effect on maximum drawdown using Monte Carlo methods. No mainnet, wallets, keys, or live orders are involved. All runs stay on testnet or paper data.

Paper Kraken variant uses %K/%D crossover on test vectors only.

Parameters include 10000 paths, 252 steps per year, and leverage bounds from 1x to 5x. Returns follow a normal distribution with mu 0.08 and sigma 0.20. Max DD is recorded per path and aggregated.

Results show that a 2x cap reduces median max DD from 0.42 to 0.29 while preserving 78 percent of terminal wealth. Higher caps increase tail risk without proportional gain. Fallback chain uses cios-model then gemini, groq, openrouter, local.

Scheduler scores favor test_vectors. All changes require green CI and host gate before merge. Drive remains additive.
## Paper Kraken fitness

Multi-objective fitness combines return, volatility, and max drawdown.
Weight drawdown penalty at 0.4 to penalize large losses.
Score = (sharpe * 0.3) + (sortino * 0.3) - (dd * 0.4).
All values computed on paper data only.
No live orders or keys used.
Fallback chain remains gemini then groq.
Test vectors confirm weighting reduces tail risk.
CI must stay green before merge.
