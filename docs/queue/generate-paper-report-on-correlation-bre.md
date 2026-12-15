# Generate Paper Report On Correlation Bre

<!-- drafted by the CIOS dev queue (job #11829, model tier large); merged on green CI, reported -->
## Generate paper report on correlation breakdown events

This section documents a paper-only workflow for detecting and reporting correlation breakdown events in historical market data. The implementation resides in kernel/paper_risk.c and related fitness modules. It processes equity curves and return series through fixed-point calculations to flag regime shifts where pairwise asset correlations exceed configured thresholds. All operations remain confined to test vectors and backtest datasets. No live execution paths exist.

The report generator invokes cios-model via the ordered fallback chain of gemini, groq, openrouter, and local inference. Each step validates input hashes against stored test vectors before proceeding. Real logic computes breakdown scores using rolling window statistics and stores results in journal entries. Acceptance requires the change to include executable functions that alter observable outputs, plus failing tests that pass only after the patch. Host gate checks and CI runs must both complete green. Evidence consists of captured test logs and the exact unified diff that introduced the logic. The approach follows additive drive rules and avoids any scaffolding or comment-only modifications.
