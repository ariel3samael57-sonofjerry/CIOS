# Generate Paper Backtest Trade Distributi

<!-- drafted by the CIOS dev queue (job #8984, model tier large); merged on green CI, reported -->
## Generate paper backtest trade distribution histogram report

This section documents the paper-only visualization stub that produces a trade distribution histogram from backtest results. The implementation runs exclusively on test data and synthetic equity curves. No mainnet connections, live orders, or wallet access occur at any stage.

The report generator invokes cios-model through a strict fallback chain of gemini, groq, openrouter, and local execution. Each step validates output format before proceeding. Real histogram logic resides in the target module, including bin calculation, frequency counting, and ASCII rendering of the distribution.

Tests exercise the full path and fail when the logic is absent or replaced by comments. Host gate checks and CI runs must both pass before merge. Evidence consists of captured test output plus the minimal unified diff that introduces the working code.

The module stays within kernel paper utilities and avoids any external dependencies beyond the documented fallback sequence. Output remains confined to console or journal logs for later inspection.
