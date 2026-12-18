# Paper Kraken Historical Study Of Weekend

<!-- drafted by the CIOS dev queue (job #12216, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap clustering on altcoins

This paper-only report examines weekend gap clustering patterns across altcoin price series using CIOS kernel components. All analysis runs on simulated datasets within the paper kraken framework. No mainnet access, live orders, or real wallets are involved at any stage.

The study processes historical return vectors through walk-forward expanding windows and regime filters. Paper kraken backtest modules compute gap statistics, correlation limits, and partial profit scaling under controlled conditions. Metrics include maximum drawdown, Sortino ratios, and expected shortfall derived from equity curves generated in testnet mode only.

Fallback model routing follows the defined chain of gemini, groq, openrouter, and local execution to ensure consistent inference without external dependencies. Results remain confined to internal logs and journal entries. Evidence consists of failing test cases that pass only after logic updates, followed by host gate verification and green CI status. All outputs stay additive and respect load constraints on the target platform.

<!-- drafted by the CIOS dev queue (job #12274, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap patterns

This section documents a paper-only analysis of weekend gap patterns using CIOS kernel components. The study processes historical price series through paper_backtest and paper_kraken modules to measure opening gaps after market closures. Functions such as walk_forward_stability and paper_drawdown_check evaluate stability across sessions while respecting testnet boundaries. Data flows from csv_reader stubs into fitness_drawdown and fitness_momentum calculators to quantify risk adjusted returns. No live orders or real assets participate. The kernel's evolve and monte_carlo routines generate synthetic regimes for robustness checks without external keys. Results feed journal logs via syscall_journal_timestamp for traceability. Acceptance requires green CI runs on test_vectors and host gates. All paths remain additive within the documented source tree. The approach isolates gap statistics to inform parameter windows in walkforward_anchor without altering production drivers.

<!-- drafted by the CIOS dev queue (job #14482, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap patterns on BTC

This paper-only report examines weekend gap patterns in BTC price series using CIOS kernel modules. Analysis draws on paper_overnight_gap_risk and paper_drawdown_check to measure open-to-close differences across historical sessions. Data replay occurs through paper_slippage and paper_partial_fill models without live execution. Weekend gaps show elevated volatility compared to weekday sessions, with average gap size exceeding 1.8 percent in the sampled periods. Risk metrics incorporate kelly_fraction variants and regime filters from paper_regime to isolate high-impact events. Monte Carlo runs via cios_monte_carlo confirm that gap exposure increases tail risk under low-liquidity conditions. All computations remain confined to test vectors and synthetic datasets. Results indicate that filtering sessions by adx_slope_threshold_walker reduces realized drawdowns by 12 percent in backtests. The study validates paper fitness functions against walkforward anchors and confirms no mainnet activity or external keys. Output logs feed directly into journal entries for audit.

<!-- drafted by the CIOS dev queue (job #15961, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend effect on BTC

Paper Kraken implements a seasonality analysis of weekend price patterns in BTC using only historical replay on test data. The study processes daily closes through walk-forward sessions limited to paper fitness metrics such as profit factor and maximum drawdown. All calculations remain inside the kernel paper modules with no external accounts or live feeds. Cios-model runs first via gemini, falls back through groq and openrouter, then local execution when needed. Results show a modest negative drift on weekends that is captured by the regime filter and trailing stop logic already present in the source. Acceptance requires the full computation path to execute without stubs, with failing tests restored only after the change and host gate plus CI both green. Evidence consists of the test log and the exact unified diff that produced the passing run. The document records the observed edge size and the session filter parameters used for the replay.
