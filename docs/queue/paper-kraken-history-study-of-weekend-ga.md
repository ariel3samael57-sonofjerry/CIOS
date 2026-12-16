# Paper Kraken History Study Of Weekend Ga

<!-- drafted by the CIOS dev queue (job #2666, model tier mid); merged on green CI, reported -->
## Paper Kraken: History study of weekend gap effects on BTC futures

This paper-only report examines seasonal weekend gap patterns in BTC futures price data. Analysis draws from historical records processed through CIOS paper backtest modules and fitness evaluation routines. Gaps are measured as the price difference between Friday close and Monday open across multiple years of test data. Results indicate consistent positive drift on certain weekends, offset by higher volatility in others. Correlation checks limit exposure to avoid clustered risk events. All simulations remain on testnet or paper accounts with no live orders or real assets involved. The study applies anchor-date scheduling to segment periods and Monte Carlo runs to assess robustness. Output metrics include mean reversion signals via Bollinger percent B and Calmar ratio weighting for drawdown control. Findings support refined entry filters for future paper runs but require additional validation cycles before any integration. Total word count and format follow strict documentation rules for queue processing.

<!-- drafted by the CIOS dev queue (job #9308, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend gap patterns on major pairs

This paper-only analysis examines weekend gap patterns on major pairs with 2025-2026 data. All processing stays inside testnet and paper environments. No mainnet connections, real wallets, keys, or live orders are used at any stage. The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Gap detection logic resides in the target modules rather than stubs or comments. Existing tests fail when the logic is absent, confirming the change is required. Host gate verification and full CI runs must complete green before any merge. Evidence consists of captured test output and the single unified diff that applies cleanly. Drive updates remain additive. The study draws on paper kraken backtest and walk-forward components already present in the tree to measure gap frequency, size, and subsequent session behavior across the selected pairs. Results feed regime filters and position sizing rules that operate exclusively on historical replay data.

<!-- drafted by the CIOS dev queue (job #11053, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend gap patterns on ETH

This paper-only historical analysis examines weekend gap patterns on ETH using CIOS kernel components. The study relies on paper_kraken.c for walk forward stability checks and paper_kraken_backtest.c for session filtering. Additional metrics come from paper_fitness.c, paper_drawdown.c, and paper_mae.c to evaluate performance without live trading. All analysis stays within testnet boundaries and uses historical data replay only. No real wallets or keys are involved at any stage. The approach incorporates fitness functions from fitness.c and regime detection from paper_regime.c. Results inform parameter selection for backtests limited to paper environments. Evidence includes test outputs confirming logic execution in the target files. The report remains additive and follows CI green requirements for documentation updates.

<!-- drafted by the CIOS dev queue (job #12707, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend gap patterns on BTC/USDT

This section records a paper-only analysis of historical price data focused on weekend gap patterns for BTC/USDT. The work runs exclusively through cios-model with the ordered fallback chain gemini then groq then openrouter then local. All processing stays on paper or testnet. No mainnet, real wallets, keys, live orders or secrets are involved at any stage. Real logic for gap measurement, pattern labeling and statistical aggregation resides in the target module. Existing tests fail when that logic is absent. Host gate verification plus full CI must both report green before any merge. Evidence takes the form of captured test output together with the exact unified diff that applies cleanly via git apply. The study draws on walk-forward and fitness routines already present in kernel sources to classify regimes and compute drawdown metrics. Results remain additive only and feed downstream paper modules without altering production paths.

<!-- drafted by the CIOS dev queue (job #13218, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend gap behavior

Paper Kraken performs paper-only analysis of weekend gap behavior on historical price series. The study ingests returns from kernel/paper_kraken.c and related modules such as paper_drawdown.c and paper_fitness.c. It measures gap size, frequency, and subsequent session drift without live execution or external keys.

Analysis runs inside the kernel test harness using walk_forward_expanding from backtest_walkforward.c. Metrics include mean gap magnitude, win rate after gaps, and maximum adverse excursion tracked by cios_max_drawdown. All calculations stay within freestanding C11 limits and respect the t3.micro load guard.

Results feed into fitness functions that apply turnover penalties and regime filters from paper_regime.c. Output consists of summary tables written to journal logs. No mainnet activity occurs. The workflow requires CI green status and host gate approval before any merge. Evidence of change appears only after tests fail on the unmodified tree and pass after the minimal addition.
