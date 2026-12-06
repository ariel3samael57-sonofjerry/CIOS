# Paper Only Study Of Funding Rate Impact 

<!-- drafted by the CIOS dev queue (job #2364, model tier large); merged on green CI, reported -->
## Paper-only study of funding rate impact on strategy returns

Analysis using simulated historical data examines how periodic funding rates alter net returns for mean-reversion and momentum strategies. All work remains confined to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders permitted at any stage. Simulated datasets incorporate realistic fee structures and rate volatility drawn from public exchange archives.

The study proceeds through cios-model with an explicit fallback chain that begins at gemini, proceeds to groq, then openrouter, and ends at local execution only when prior options are unavailable. Each run records input parameters, output metrics, and any divergence between expected and observed funding effects. Results are stored as additive entries in the designated queue directory to preserve prior artifacts.

Validation steps compare simulated equity curves against baseline scenarios that omit funding costs. Differences in Sharpe ratio, maximum drawdown, and cumulative return are tabulated for multiple rate regimes. The process favors the most reliable remote model at each step rather than defaulting to local execution. All outputs remain strictly documentary and contain no executable commands or configuration secrets.
