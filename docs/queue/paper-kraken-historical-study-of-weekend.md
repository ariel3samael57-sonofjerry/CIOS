# Paper Kraken Historical Study Of Weekend

<!-- drafted by the CIOS dev queue (job #12216, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap clustering on altcoins

This paper-only report examines weekend gap clustering patterns across altcoin price series using CIOS kernel components. All analysis runs on simulated datasets within the paper kraken framework. No mainnet access, live orders, or real wallets are involved at any stage.

The study processes historical return vectors through walk-forward expanding windows and regime filters. Paper kraken backtest modules compute gap statistics, correlation limits, and partial profit scaling under controlled conditions. Metrics include maximum drawdown, Sortino ratios, and expected shortfall derived from equity curves generated in testnet mode only.

Fallback model routing follows the defined chain of gemini, groq, openrouter, and local execution to ensure consistent inference without external dependencies. Results remain confined to internal logs and journal entries. Evidence consists of failing test cases that pass only after logic updates, followed by host gate verification and green CI status. All outputs stay additive and respect load constraints on the target platform.

<!-- drafted by the CIOS dev queue (job #12274, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical study of weekend gap patterns

This section documents a paper-only analysis of weekend gap patterns using CIOS kernel components. The study processes historical price series through paper_backtest and paper_kraken modules to measure opening gaps after market closures. Functions such as walk_forward_stability and paper_drawdown_check evaluate stability across sessions while respecting testnet boundaries. Data flows from csv_reader stubs into fitness_drawdown and fitness_momentum calculators to quantify risk adjusted returns. No live orders or real assets participate. The kernel's evolve and monte_carlo routines generate synthetic regimes for robustness checks without external keys. Results feed journal logs via syscall_journal_timestamp for traceability. Acceptance requires green CI runs on test_vectors and host gates. All paths remain additive within the documented source tree. The approach isolates gap statistics to inform parameter windows in walkforward_anchor without altering production drivers.
