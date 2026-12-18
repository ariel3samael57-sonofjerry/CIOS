# Paper Krakenbot Study Of Consecutive Win

<!-- drafted by the CIOS dev queue (job #15867, model tier large); merged on green CI, reported -->
## Paper krakenbot: Study of consecutive win streak distribution

This section examines consecutive win streak distributions drawn from test archives in the CIOS kernel. All work remains limited to paper and testnet runs on historical data. No mainnet activity, real wallets, keys, or live orders appear at any stage. The analysis employs the cios-model pipeline with the ordered fallback chain of gemini, followed by groq, then openrouter, and finally local execution when prior stages are unavailable.

Kernel sources such as paper_kraken.c, paper_kraken_backtest.c, and paper_kraken_filter.c supply the base routines for session filtering, correlation checks, and multi-timeframe backtests. These components feed streak calculations without introducing new stubs or comment scaffolding. Acceptance requires that tests fail in the absence of the added logic, that the host gate passes, and that CI reports green status. Evidence consists of captured test output together with the precise diff that produced the change.

The resulting distribution data supports later fitness and risk modules while preserving strict separation between paper archives and any production path. Word count and format constraints ensure the document stays concise and directly usable.
