# Paper Study Of Weekend Gap Effects On Bt

<!-- drafted by the CIOS dev queue (job #2561, model tier large); merged on green CI, reported -->
## Paper study of weekend gap effects on BTC pairs 2024-2026

This study examines historical weekend gap effects on BTC trading pairs between 2024 and 2026. The focus lies on volatility clustering patterns that emerge after market closures. Data from public sources will be processed through paper backtesting only. All runs remain confined to testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The analysis applies cios-model with a fallback sequence of gemini, groq, openrouter, and local execution. Kernel components such as paper_backtest.c and paper_fitness.c provide the simulation framework. Buffer cache and journal modules support data handling during repeated test cycles. Results track gap size, subsequent price movement, and clustering duration across multiple pairs.

Output stays limited to summary statistics and observed patterns. Each iteration records outcomes without altering source files outside the designated queue directory. The approach follows additive documentation rules and avoids any production deployment paths.

## Paper study of weekend gap effects on BTC volatility clustering

This study examines weekend gap effects on BTC volatility clustering using only archived testnet-style data sets. The analysis runs under cios-model with the specified fallback chain of gemini, groq, openrouter, and local execution. All processing stays within paper or testnet boundaries and excludes any mainnet activity, live orders, or external keys.

The workflow begins with data ingestion from preserved testnet archives. Gap detection identifies price discontinuities between Friday close and Monday open. Volatility clustering metrics apply standard statistical measures to quantify persistence after each gap. Results feed into a controlled backtest harness that records outcomes without altering source files.

CIOS kernel components such as paper_backtest.c and paper_fitness.c supply the execution environment. Output remains limited to summary statistics and annotated logs. The document records only reproducible steps that fit within existing scheduler constraints and t3.micro load limits. All observations stay factual and confined to the archived data scope.

<!-- drafted by the CIOS dev queue (job #14332, model tier large); merged on green CI, reported -->
## Paper study of weekend gap effects on BTC strategies

This paper-only study measures weekend gap impact on BTC strategies with public historical datasets. CIOS kernel components such as paper_backtest, paper_drawdown, paper_fitness, and batch_walkforward supply the required simulation logic. All runs stay inside testnet or paper boundaries with no mainnet access, wallets, or live orders. The cios-model executes analysis through the ordered fallback chain of gemini, groq, openrouter, and local. Metrics track overnight gap risk, maximum drawdown, and regime-adjusted fitness. Evidence consists of failing test output before the change plus the exact unified diff that restores passage. Host gate checks and full CI must remain green. The document records only additive updates to existing paper modules and avoids any scaffolding or stub replacements. Word count and format follow documented constraints for queue entries.
