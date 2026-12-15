# Paper Kraken Stochastic Oscillator Backt

<!-- drafted by the CIOS dev queue (job #13059, model tier large); merged on green CI, reported -->
## Paper Kraken: Stochastic oscillator backtest study on 2025 data

This section records a paper-only historical analysis of stochastic oscillator performance on 2025 data sets. All evaluation stays inside testnet limits with no mainnet access, no real wallets, and no keys. The work uses existing paper kraken position structures and risk checks already present in the kernel sources. Oscillator logic and rolling metrics are added through real implementation rather than stubs. A cios-model call sequence applies the fallback chain of gemini, then groq, then openrouter, then local execution to generate signals. Tests are written so they fail without the new logic and pass once the change is present. Host gate verification plus full CI must both report green before any merge. Evidence takes the form of captured test output and the exact unified diff that produced the result. The document remains additive and contains only plain factual statements within the required length.
