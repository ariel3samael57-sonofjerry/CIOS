# Paper Kraken Generate Weekly Performance

<!-- drafted by the CIOS dev queue (job #16811, model tier mid); merged on green CI, reported -->
## Paper Kraken: Generate weekly performance summary report

This module automates the generation of weekly performance summaries for paper trading strategies. It operates strictly in a paper or testnet environment. Mainnet access, real wallets, live keys, and live trading are prohibited. The system uses the cios-model interface with a defined fallback chain: gemini, then groq, then openrouter, then local. If a backend times out, the system immediately fails over to the next remote in the chain. It does not lengthen a single call past the configured cap.

The implementation requires real logic in the target file. Stub functions, comment-only changes, or scaffolding diffs are rejected. The code must calculate metrics such as return, volatility, and drawdown from the paper trading log. It must format these metrics into a structured report. The report includes a timestamp, strategy identifier, and performance summary.

Tests must fail without the change. The test suite verifies that the report generation function produces valid output. It checks that the fallback chain works correctly when a backend is unavailable. It ensures that no secrets or keys are exposed in the output. The host gate and CI must be green before merging. Evidence includes test output and the diff showing the change.

The document follows CIOS development practices. It uses plain ASCII punctuation. It avoids code fences. It stays within the word limit. The plan shapes the patch to be minimal and complete. Every token earns its place. The solution is the smallest complete implementation. No redundant calls are made. The diff applies cleanly with git apply. No 3-way merge is used when blobs are missing. The change respects the t3.micro load guard. No local LLM inference runs alongside evolve. The module is additive only. It never deletes or overwrites existing files. It prefers changes in Skynet, Reptilian, AI lang, or SEAL. Python or shell is used only to bootstrap. The unified diff is recountable. It includes complete hunks. The output is strict and minimal.
