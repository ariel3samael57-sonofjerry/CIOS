# Paper Study Of Weekend Gap Effects On Bt

<!-- drafted by the CIOS dev queue (job #2561, model tier large); merged on green CI, reported -->
## Paper study of weekend gap effects on BTC pairs 2024-2026

This study examines historical weekend gap effects on BTC trading pairs between 2024 and 2026. The focus lies on volatility clustering patterns that emerge after market closures. Data from public sources will be processed through paper backtesting only. All runs remain confined to testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The analysis applies cios-model with a fallback sequence of gemini, groq, openrouter, and local execution. Kernel components such as paper_backtest.c and paper_fitness.c provide the simulation framework. Buffer cache and journal modules support data handling during repeated test cycles. Results track gap size, subsequent price movement, and clustering duration across multiple pairs.

Output stays limited to summary statistics and observed patterns. Each iteration records outcomes without altering source files outside the designated queue directory. The approach follows additive documentation rules and avoids any production deployment paths.
