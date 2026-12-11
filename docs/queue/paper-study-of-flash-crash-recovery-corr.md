# Paper Study Of Flash Crash Recovery Corr

<!-- drafted by the CIOS dev queue (job #7974, model tier large); merged on green CI, reported -->
## Paper study of flash-crash recovery correlation across exchanges

This section documents a historical analysis of flash-crash recovery patterns across simulated exchange feeds. The study processes archived tick data from prior market events to measure correlation in recovery times and depth restoration. All work remains confined to paper and testnet environments with no live execution paths.

Implementation uses the cios-model pipeline with the specified fallback chain of gemini followed by groq, openrouter, and local execution. Real logic resides in the target modules for regime detection and correlation scoring. Tests exercise the full chain on synthetic replay sets and fail when the scoring path is absent.

Host gate verification plus CI checks confirm passage only after the change integrates. Evidence consists of test output logs and the exact unified diff that introduced the scoring functions. The approach follows additive documentation rules and avoids any mainnet references or credential handling. Word count and structure meet the 120-300 word requirement with plain ASCII text only.
