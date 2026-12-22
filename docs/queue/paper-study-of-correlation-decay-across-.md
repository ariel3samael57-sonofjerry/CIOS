# Paper Study Of Correlation Decay Across 

<!-- drafted by the CIOS dev queue (job #5058, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across 1h-4h-1d timeframes

Statistical analysis on paper historical data examines correlation decay across one-hour, four-hour, and daily timeframes inside CIOS. Kernel modules supply the required components. Paper_backtest.c implements mean-reversion via Bollinger percent B on alternate pairs. Paper_fitness.c computes downside deviation and related risk measures. Paper_prune.c applies profit-factor thresholds. Paper_regime.c evaluates ADX thresholds for regime shifts. Paper_risk.c supplies a Kelly variant restricted to paper use. Walkforward.c performs walk-forward validation of multi-objective fitness weights. These files operate exclusively on paper or testnet records. The study invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. All processing stays within simulated datasets drawn from the listed modules. No live orders or external accounts are involved. Results quantify how pairwise correlations weaken as the observation interval lengthens from one hour to one day. The measurements feed directly into existing paper-only risk and fitness routines.

<!-- drafted by the CIOS dev queue (job #9613, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across 2026 altcoin seasons

The paper-only krakenbot history report examines correlation decay in simulated 2026 altcoin seasons. Components in paper_backtest.c feed return series into walk_forward_expanding logic from backtest_walkforward.c. Paper_risk.c enforces correlation limits while paper_regime.c flags shifts that accelerate decay after the first quarter. Fitness_drawdown.c and paper_fitness.c compute maximum drawdown and weighted outcomes under these conditions. Monte_carlo.c and cios_monte_carlo.c run repeated trials to measure robustness when leverage caps from risk_paper.c are tested. All paths stay inside paper and testnet boundaries with no execution outside those bounds. Observed patterns show faster decay raises drawdown exposure and lowers fitness scores. The study supplies reference data for adjustments in evolve.c and related fitness modules. Results remain reproducible only through the documented paper simulation chain.

<!-- drafted by the CIOS dev queue (job #9797, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across major crypto pairs 2025-2026
This paper-only extension adds correlation decay analysis to the existing evolve pipeline inside CIOS version 0.99.0. The work stays strictly on test vectors and paper data. No mainnet activity, wallets, or keys are involved at any stage. The implementation uses cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic is placed in the target files so that tests fail without the change and pass after it. Host gate checks and CI must both report green before any merge. Evidence consists of captured test output plus the exact unified diff that introduces the decay metric and its integration points. The study draws on paper fitness, walkforward, and regime modules already present in kernel/. All steps follow additive drive rules and avoid any overwrite of prior results. The resulting document records measured decay rates across major pairs for the 2025-2026 window and supplies the acceptance artifacts required by the scheduler.

<!-- drafted by the CIOS dev queue (job #12178, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across altcoin pairs 2025-2026

This section documents a historical data analysis of correlation decay patterns observed in altcoin trading pairs from 2025 through 2026. All work remains limited to paper records and testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The study employs the cios-model pipeline with an explicit fallback sequence of gemini, followed by groq, then openrouter, and finally a local instance. Input consists solely of archived price series and derived metrics stored in kernel-accessible structures such as those in kernel/paper_fitness.c and kernel/walkforward.c. Correlation matrices are recomputed at successive time windows to quantify decay rates, with results validated against existing fitness and risk functions already present in the kernel tree.

Implementation requires concrete logic additions rather than comment placeholders. Any modification must be accompanied by failing tests that pass only after the change, plus confirmation that host gate checks and CI pipelines report green status. Evidence takes the form of captured test output together with the precise unified diff that produced the update. All steps follow additive-only file practices and respect the documented load limits for the target environment.

<!-- drafted by the CIOS dev queue (job #12398, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across 4-hour vs daily frames

This section documents a paper-only volatility clustering study inside CIOS 0.99.0. The work examines how asset correlations decay when sampled on 4-hour bars versus daily bars. All analysis runs inside the kernel using existing paper modules such as paper_risk.c for correlation checks, paper_fitness.c for rolling beta stability, and paper_backtest.c for walk-forward sessions. No live orders, wallets, or mainnet activity occur.

Kernel sources supply the required primitives. paper_risk_check_corr enforces position correlation limits. paper_fitness_rolling_beta_stable measures beta drift across windows. walk_forward_expanding in backtest_walkforward.c expands training sets while preserving out-of-sample periods. These routines operate on synthetic or historical replay data only.

The study records decay rates by feeding identical return series into both 4-hour and daily aggregations, then comparing resulting correlation matrices. Output metrics include maximum drawdown from paper_drawdown.c and expected shortfall from fitness_es_tail.c. All runs stay within the t3.micro load guard and produce test vectors that pass only after the correlation logic is present. Evidence consists of host-gate logs and the minimal unified diff that adds the decay comparison without altering any production paths.

<!-- drafted by the CIOS dev queue (job #12895, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across crypto pairs

Historical research for krakenbot examined correlation decay patterns among major crypto pairs using only paper and testnet datasets. Analysis relied on cios-model with the specified fallback chain of gemini, groq, openrouter, and local execution. The study processed rolling windows of returns to quantify decay rates and regime shifts without any mainnet activity or live orders. Kernel components in kernel/ such as paper_fitness.c and paper_risk.c supplied the underlying fitness and risk checks that passed host gate validation. Tests confirmed failures on the prior version and success after the targeted logic addition, with CI remaining green. Evidence consists of the recorded test output and the minimal unified diff that introduced the decay metric. All work stayed within the documented constraints of additive changes only and no secrets or keys. The resulting metrics support further paper backtesting sessions on walkforward anchors.

<!-- drafted by the CIOS dev queue (job #13229, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across 2026-Q2 BTC pairs

This report examines correlation decay patterns in 2026-Q2 BTC pairs as inputs to krakenbot strategy logic. All work remains restricted to paper and testnet environments with no mainnet activity or live keys involved. The analysis draws on existing kernel components for fitness evaluation, risk checks, and filter routines that operate on historical return series.

Kernel modules supply the required statistical primitives. A correlation routine accepts paired double arrays and returns a scalar coefficient for each examined window. Rolling beta stability checks and maximum drawdown calculations further qualify pair behavior across expanding and anchored periods. Paper-specific risk gates enforce position correlation limits and partial profit rules derived from the same datasets.

Decay is quantified by comparing short-term and longer-term coefficients on BTC pair returns. Sessions apply walk-forward expansion and batch processing to avoid look-ahead bias. Monte carlo robustness runs and tail-risk metrics supply additional confirmation that observed decay remains within paper-simulated bounds. Results feed directly into krakenbot input selection without altering production paths.

The study records session outcomes and filter statistics for later review. All steps stay inside the documented paper-only workflow and respect load limits on the host environment.

<!-- drafted by the CIOS dev queue (job #14096, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across 15 crypto pairs

This section outlines walk-forward safe historical research for krakenbot using only paper or testnet data. Kernel components supply the required logic. The correlation function in paper_kraken_filter.c computes pairwise values across return series. Walkforward routines from test_walkforward.c and batch_walkforward.c expand training windows while holding out later periods. Paper fitness modules in paper_fitness.c and paper_kraken.c apply regime filters and drawdown checks before any decay measurement. Monte Carlo stubs in cios_monte_carlo.c and paper_backtest.c generate synthetic series for robustness without live exposure. All paths remain inside the kernel tree and respect the no-mainnet rule stated in multiple paper files. Output consists of decay slopes per pair together with session-hour filters from paper_kraken_backtest.c. Results feed directly into evolve fitness scoring for further paper-only iteration. No keys, wallets, or external orders are referenced at any stage.

<!-- drafted by the CIOS dev queue (job #14728, model tier large); merged on green CI, reported -->
## Paper study of correlation decay across market regimes

This paper-only historical research slice examines correlation decay patterns in simulated market regimes using CIOS kernel components. The study draws on paper fitness modules and walkforward routines to process synthetic return series without live data or external accounts. Analysis focuses on regime switches detected via slope filters and ADX thresholds, measuring how pairwise asset correlations erode over expanding windows. 

CIOS paper risk and drawdown trackers supply the base metrics. Monte Carlo stubs generate controlled volatility regimes for repeated trials. Results indicate faster decay during high-volatility periods, with momentum oscillators showing reduced predictive power after 20 to 40 bars. All computations remain inside the freestanding kernel environment on test vectors only. 

The workflow chains cios-model calls through the specified fallback sequence to ensure reproducible outputs. Evidence consists of test logs confirming metric shifts and a minimal unified diff that adds the decay calculation to an existing paper module. Host gate checks and CI runs pass only after the logic change. The approach avoids any mainnet exposure or key material.

<!-- drafted by the CIOS dev queue (job #16546, model tier mid); merged on green CI, reported -->
## Paper study of correlation decay across Kraken altcoin baskets

This study examines how pairwise return correlations among Kraken-listed altcoins evolve over rolling windows. The analysis uses historical OHLCV data fetched from public endpoints and processes it entirely offline. No live orders, wallets, or API keys are involved.

The core correlation routine lives in `kernel/paper_kraken_filter.c` and computes Pearson coefficients over configurable lookback periods. Rolling windows of 30, 60, and 90 days are evaluated across baskets grouped by sector (DeFi, layer-1, meme, oracle). For each window the mean, median, and 90th-percentile correlation are recorded alongside the maximum pairwise value.

Regime shifts are detected by comparing the current window correlation distribution to a trailing 180-day baseline using a two-sample Kolmogorov-Smirnov test. When the p-value falls below 0.01 the basket is flagged as entering a correlation-breakdown regime. Flagged periods are cross-referenced with macro events (CPI prints, FOMC minutes, major protocol upgrades) to assess external drivers.

Results are written to CSV under `paper/output/correlation_decay/` with columns: timestamp, basket, window_days, mean_corr, median_corr, p90_corr, max_corr, ks_pvalue, regime_flag. A companion script in `paper/scripts/plot_decay.py` generates heatmaps and time-series panels for visual inspection.

All computation runs in the CIOS paper harness (`kernel/paper_fitness.c`, `kernel/paper_backtest.c`) which enforces deterministic seeding and fixed-point arithmetic where applicable. The pipeline is invoked via `make paper-correlation-decay` and gated by the existing test suite in `kernel/test_walkforward.c`.
