# Generate Backtest Summary For Rsi Macd C

<!-- drafted by the CIOS dev queue (job #6860, model tier large); merged on green CI, reported -->
## Generate backtest summary for RSI+MACD combined paper strategies

This document describes automated generation of backtest summaries for RSI plus MACD combined paper strategies inside CIOS version 0.99.0. All work remains paper or testnet only. No mainnet access, real wallets, keys, secrets, or live orders are permitted at any stage.

The flow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Output is a PDF report produced from paper fitness metrics, regime filters, and walk-forward results already present in kernel/paper_fitness.c, kernel/paper_backtest.c, and kernel/walkforward.c. Real logic executes inside the target modules rather than stubs or comments. Tests must fail without the added path, and the host gate plus CI must report green before merge.

Evidence consists of captured test output plus the exact unified diff that introduced the change. The implementation stays additive, respects the t3.micro load guard, and avoids any deletion or overwrite of existing Drive files. Only the smallest complete set of edits is applied.
