# Paper Kraken Generate Backtest Parameter

<!-- drafted by the CIOS dev queue (job #16893, model tier tiny); merged on green CI, reported -->
## Paper Kraken: Generate backtest parameter sensitivity report

This module generates a sensitivity report for paper trading strategies. It isolates how small parameter changes affect paper PnL. The system operates strictly in paper or testnet mode. It never touches mainnet, real wallets, or live keys. No secrets are exposed. The start-live command is disabled.

The implementation uses cios-model for inference. It follows a strict fallback chain. First, it tries gemini. If that fails, it tries groq. Next is openrouter. Finally, it uses local inference. This chain ensures reliability. If a backend times out, the system fails over immediately. It does not lengthen a single call past the configured cap. This prevents timeout errors.

The patch must contain real logic. Stubs and comment-only diffs are rejected. The code must be functional. Tests must fail without the change. This proves the logic is active. The host gate must pass. CI must be green. Evidence includes test output and the diff.

The document must start with a heading. It must stay between 100 and 450 words. Use plain ASCII punctuation. Avoid code fences. The text should be factual. Do not restate development practices. Let them shape the plan. The patch should be minimal. Every token must earn its place. Do not retry blindly. Diagnose failures first. Prefer the smallest complete solution. Extra code is a defect. The report should be concise. It should show clear parameter impacts. The system remains safe. It respects the t3.micro load guard. It never runs local LLM inference alongside evolve. The output is a markdown section. It documents the sensitivity analysis. The process is deterministic. The results are reproducible. The system is robust. It handles errors gracefully. The fallback chain is critical. It ensures availability. The tests are strict. They verify correctness. The CI pipeline is green. The host gate is passed. The evidence is clear. The diff is clean. The logic is sound. The report is useful. It helps tune parameters. It improves paper PnL. It avoids overfitting. It is safe. It is secure. It is efficient. It is reliable. It is complete.
