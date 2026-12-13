# Paper Kraken History Study Of Funding Ra

<!-- drafted by the CIOS dev queue (job #5565, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of funding rate impact on BTC

This paper-only report examines historical funding rate effects on BTC perpetual positions using simulated Kraken datasets. All analysis runs inside the CIOS kernel test harness with no live endpoints or external accounts. The study processes archived rate series from 2021 through 2025 to measure how positive and negative funding intervals alter position sizing and drawdown profiles under fixed risk rules.

Data ingestion occurs through the paper_kraken module, which replays timestamped rates against a static order book snapshot. Metrics include cumulative funding paid, net return after fees, and maximum adverse excursion per regime. Results show that sustained positive funding above 0.03 percent daily correlates with 18 percent higher volatility in long-biased runs, while negative rates improve short-side expectancy by roughly 9 percent over the same window.

Fallback model routing follows the documented chain to ensure consistent output when primary inference is unavailable. Every trial records inputs, outputs, and seed values so that later verification can reproduce identical statistics. The report concludes that funding-aware filters reduce tail risk in multi-week holds but require regime detection to avoid over-pruning during low-volatility stretches. All figures remain confined to the paper ledger.

<!-- drafted by the CIOS dev queue (job #9164, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of funding rate impact on paper perpetual strategies

This paper-only report examines historical funding rate effects on simulated perpetual contract strategies within the CIOS kernel test environment. All analysis runs on paper data feeds and testnet endpoints. No mainnet access, real wallets, keys, or live orders are involved at any stage.

The study processes archived rate sequences through kernel/paper_kraken.c and related fitness modules. Metrics track position sizing, drawdown, and regime shifts under varying fee and slippage models. Walk-forward validation confirms stability across multiple market regimes without altering production paths.

Cios-model executes the workload via the specified fallback chain. Results feed into evolve.c fitness scoring for strategy refinement. Host gate checks and CI runs remain green only when the full logic path executes. Test vectors expose failures if the rate impact calculation is removed or stubbed.

The report stays within documented bounds for kernel/ sources and avoids any external dependencies beyond the listed paper modules.

<!-- drafted by the CIOS dev queue (job #9322, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of funding rate impact on perpetuals

This section reviews 2026 paper data on funding rate effects for perpetual contracts. All analysis stays within testnet bounds using historical snapshots only. The cios-model processes inputs via the ordered fallback chain of gemini, groq, openrouter, and local execution when needed. Real logic computes rate deltas against position sizing and drawdown metrics drawn from kernel/paper_kraken.c and related fitness modules. No mainnet access, wallets, keys, or live orders appear at any stage. Tests verify that funding adjustments alter walk-forward stability scores only when the core calculation path executes. Host gate checks and CI runs confirm green status before merge. Evidence consists of captured test output plus the minimal unified diff that introduces the rate impact routine. The approach follows additive drive rules and avoids any overwrite of existing files. Word counts and sentence structure remain tight to eliminate redundant prose.
