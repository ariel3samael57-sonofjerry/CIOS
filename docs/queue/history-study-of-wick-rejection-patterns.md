# History Study Of Wick Rejection Patterns

<!-- drafted by the CIOS dev queue (job #7942, model tier large); merged on green CI, reported -->
## History study of wick-rejection patterns on 1h BTC (paper)

This section records paper-only historical research on wick-rejection patterns observed in one-hour BTC price data. All analysis stays within testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study employs the cios-model pipeline with an explicit fallback chain of gemini, followed by groq, then openrouter, and finally a local instance when prior options are unavailable. 

Paper backtest modules such as paper_backtest, paper_fitness, and paper_risk supply the required logic for position sizing, slippage replay, and regime detection. Wick-rejection signals are evaluated against historical depth snapshots and mean-reversion rules without any execution on external venues. Test vectors confirm that the rejection filter produces measurable differences in simulated equity curves only when the full chain of checks is active. Host gate verification and CI results remain green after each incremental addition. The resulting metrics stay confined to paper fitness scores and walk-forward stability checks.
