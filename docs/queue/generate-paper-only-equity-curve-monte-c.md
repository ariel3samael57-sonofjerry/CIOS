# Generate Paper Only Equity Curve Monte C

<!-- drafted by the CIOS dev queue (job #9489, model tier large); merged on green CI, reported -->
## Generate paper-only equity curve Monte-Carlo report

This document covers the bootstrap resampling study of strategy robustness through paper-only equity curve generation. All work stays limited to testnet or simulated data. No mainnet activity, real wallets, keys, secrets, or live-start commands appear at any stage.

Execution uses cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and local as final option. The target must contain actual logic rather than stubs, comment placeholders, or scaffolding. Tests must fail without the change. Verification requires host gate passage plus green CI status, backed by captured test output and the exact diff that produced the result.

The Monte-Carlo path draws from existing kernel modules that supply fixed-point fitness, paper backtest helpers, and portable random sources. Changes remain additive. Output stays within documented word and format limits while preserving plain ASCII structure.
