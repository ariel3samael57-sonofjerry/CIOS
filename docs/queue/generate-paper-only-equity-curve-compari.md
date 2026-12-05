# Generate Paper Only Equity Curve Compari

<!-- drafted by the CIOS dev queue (job #2099, model tier mid); merged on green CI, reported -->
## Generate paper-only equity curve comparison report for 10 strategies

Automated summary using existing backtest outputs produces equity curves for ten distinct strategies. All processing stays on paper or testnet data. No mainnet activity, real wallets, keys, secrets, or live orders occur at any stage. The workflow invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when prior steps fail. Outputs remain additive and confined to documented directories. Each curve records drawdown, final equity, and trade count without external dependencies. The resulting report lists strategies by identifier, shows side-by-side metrics, and notes any data gaps from prior runs. Generation completes only after verification that all inputs derive from recorded test vectors. This produces a compact, reproducible comparison suitable for further analysis within the kernel documentation tree.
