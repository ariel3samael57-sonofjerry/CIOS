# Walk Forward Study Of Slippage Impact On

<!-- drafted by the CIOS dev queue (job #14394, model tier large); merged on green CI, reported -->
## Walk-forward study of slippage impact on high-frequency paper strategies

This section records a historical paper-only analysis of slippage effects on high-frequency strategies inside CIOS 0.99.0. The study draws exclusively from kernel/paper_slippage.c for depth-snapshot replay and kernel/walkforward.c together with kernel/test_walkforward.c and kernel/backtest_walkforward.c for expanding-window sessions. All runs remain on test vectors; no mainnet, wallets, or live orders are involved.

The workflow invokes cios-model with the ordered fallback gemini then groq then openrouter then local. Each session loads returns from prior paper logs, applies the slippage model, and recomputes fitness after regime filters. Acceptance requires the target logic to execute fully, host gate checks to pass, and CI to remain green. Evidence consists of the failing test output before the change and the unified diff that restores passing status.

Results show measurable degradation in Calmar ratio once realistic slippage is injected, confirming the need for tighter position sizing in the paper regime. The entire process stays additive within the documented kernel sources and respects the t3.micro load guard.
