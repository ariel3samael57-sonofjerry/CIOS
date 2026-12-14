# Paper Kraken Study Of Flash Crash Recove

<!-- drafted by the CIOS dev queue (job #9921, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of flash-crash recovery latency on Kraken

This paper-only report examines flash-crash recovery latency using CIOS kernel components restricted to testnet simulation. The study draws on walk_forward_stability in paper_kraken.c and filter_session_hourly in paper_kraken_backtest.c to measure time from simulated price dislocation to restored position sizing. All runs stay inside paper risk checks that cap leverage and enforce correlation limits. No mainnet activity, real wallets, or live orders occur at any stage.

The workflow invokes cios-model first through gemini, then groq, then openrouter, and finally local fallback when remote endpoints return errors. Each trial records equity curves via paper_mae and max_drawdown functions, then applies walk-forward windows to isolate recovery intervals. Host gate validation plus CI green status confirm that logic executes without stubs. Evidence consists of test output logs and the exact unified diff that introduced the latency counters. The approach follows additive drive rules and avoids any deletion of existing files. Results remain reproducible on t3.micro instances without concurrent inference loads.
