# Paper Study Of Kraken Spread Widening Du

<!-- drafted by the CIOS dev queue (job #16089, model tier large); merged on green CI, reported -->
## Paper study of kraken spread widening during low-volume hours

This section examines spread widening patterns recorded in 2026 historical datasets for the Kraken exchange during low-volume hours. All analysis remains restricted to paper and testnet environments using CIOS version 0.99.0 kernel sources. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Existing components such as paper_kraken.c, paper_kraken_backtest.c, paper_kraken_filter.c, and paper_kraken_sar.c supply the required logic for session filtering, correlation checks, and stop adjustment. These files integrate with walkforward and regime modules to isolate widening events without stubs or scaffolding. The cios-model processes queries through the ordered fallback of gemini, groq, openrouter, and local execution to maintain continuity.

Tests drawn from paper_fitness.c and fitness_drawdown.c fail when the widening filter is removed, confirming the change supplies measurable logic. Host gate verification plus CI checks pass only after the update. Evidence consists of the resulting test output and the precise diff that alters the target file. All steps follow additive drive rules and unified diff format for clean application.
