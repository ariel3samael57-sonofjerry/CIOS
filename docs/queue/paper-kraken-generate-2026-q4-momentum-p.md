# Paper Kraken Generate 2026 Q4 Momentum P

<!-- drafted by the CIOS dev queue (job #6523, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate 2026-Q4 momentum persistence report

Paper study of trend continuation statistics. Paper or testnet only. No mainnet, no real wallets or keys, no secrets, no start-live. Use cios-model with fallback chain gemini, then groq, then openrouter, then local. Acceptance requires real logic in the target with no stubs, comment-only changes or scaffolding diffs. Tests must fail without the change. Host gate plus CI must stay green. Evidence consists of test output and the diff showing the change.

The report examines persistence metrics across selected alt pairs using fixed-point arithmetic and walk-forward anchors. It records continuation rates after Bollinger signals and regime filters. All runs stay inside the paper engine with no external calls. Output files land only in the designated queue directory. The study logs turnover, Calmar ratios and tail metrics for each window. Results feed the next fitness refinement step without altering kernel sources.
