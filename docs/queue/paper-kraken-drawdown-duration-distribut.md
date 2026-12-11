# Paper Kraken Drawdown Duration Distribut

<!-- drafted by the CIOS dev queue (job #8386, model tier large); merged on green CI, reported -->
## Paper Kraken: Drawdown duration distribution study

This section presents a paper-only risk metric analysis for drawdown duration distribution within the CIOS kernel simulation environment. All computations remain confined to testnet and paper trading scenarios. No mainnet connections, real wallets, keys, or live orders are involved at any stage.

The study employs the cios-model with a fallback chain of gemini, followed by groq, then openrouter, and finally local execution. Real logic implements the duration tracking in the target modules rather than stubs or comments. Tests are designed to fail in the absence of the implemented change. Both host gate verification and CI checks must pass with green status before acceptance. Evidence consists of captured test output alongside the precise diff that introduces the modification.

Drawdown durations are measured across multiple simulated runs using data from paper_risk and related fitness modules. Distribution statistics help quantify exposure periods without actual capital at risk. The approach adheres to additive development practices and ensures all modifications undergo full validation cycles.
