# Paper Kraken Autocorrelation Decay Study

<!-- drafted by the CIOS dev queue (job #9411, model tier large); merged on green CI, reported -->
## Paper Kraken: Autocorrelation decay study on returns series

This section documents a paper-only historical analysis of autocorrelation decay on returns series within the CIOS kernel. The study processes data from paper_kraken.c and related files such as paper_backtest.c and paper_fitness.c. All operations remain confined to test vectors and simulated series. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The analysis applies cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution. Real logic resides in the target implementation. Tests must fail without the change and pass after it. Host gate checks and CI must both report green before merge. Evidence consists of test output logs together with the unified diff that introduces the decay measurement.

The work follows additive drive rules and unified diff format for all updates. Changes target only workflow or CI dependencies when required. Kernel sources in kernel/ stay untouched except for verified paper modules. This approach ensures minimal output while confirming stability across walk-forward windows listed in the source tree.
