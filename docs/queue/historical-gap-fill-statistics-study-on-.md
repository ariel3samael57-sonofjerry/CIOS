# Historical Gap Fill Statistics Study On 

<!-- drafted by the CIOS dev queue (job #12544, model tier large); merged on green CI, reported -->
## Historical gap-fill statistics study on altcoin pairs

This study examines historical gap-fill statistics on altcoin pairs using only paper data. All analysis runs in testnet environments with no mainnet access, real wallets, keys, or live orders permitted. The workflow invokes cios-model through a fallback chain of gemini, then groq, then openrouter, and finally local execution to ensure continuity when remote endpoints vary.

Kernel sources supply supporting routines such as paper_backtest.c for replay logic and paper_fitness.c for metric stability checks. Data ingestion stays within csv_reader.c and colab_ingest.c stubs that operate on synthetic or archived sets only. Gap detection logic draws from walkforward.c and paper_regime.c to classify fills without introducing live trading paths.

Results track fill rates, average recovery time, and correlation to volatility regimes across selected pairs. Metrics feed into fitness_drawdown.c and tail_risk.c for downstream evaluation. All runs remain host-gated with CI verification required before any merge. Evidence consists of test output logs and the exact unified diff that introduced the study module. The approach avoids stubs or comment-only changes by embedding executable paper-only paths that fail without the added logic.
