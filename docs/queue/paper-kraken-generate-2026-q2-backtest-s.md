# Paper Kraken Generate 2026 Q2 Backtest S

<!-- drafted by the CIOS dev queue (job #12356, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate 2026-Q2 backtest summary for 50 candidates

Paper Kraken automation produces the 2026-Q2 backtest summary for fifty candidates under strict paper-only rules. The process invokes cios-model first through gemini, then falls back to groq, openrouter, and local execution if needed. All steps remain confined to testnet or simulated data with no mainnet access, wallets, keys, or live orders permitted. Real logic executes inside the target module so that tests fail without the update and pass only after the change. Host gate checks and full CI runs must both report green before any merge. Evidence consists of captured test output plus the exact unified diff that introduced the working implementation. The resulting summary document stays within the queue directory and records only additive content. This approach ensures the report reflects verified fitness metrics and regime stability without introducing stubs or scaffolding.
