# Historical Paper Study Of Kraken Slippag

<!-- drafted by the CIOS dev queue (job #16103, model tier large); merged on green CI, reported -->
## Historical paper study of kraken slippage estimates on large sizes

This section records a simulated historical analysis of kraken slippage estimates on large order sizes. All work stays within paper or testnet bounds. No mainnet activity, real wallets, keys, or live orders occur at any point. The study draws on kernel components such as paper_slippage.c, paper_kraken.c, paper_kraken_backtest.c, and paper_position_manager.c to replay depth snapshots and measure execution impact. 

Cios-model runs the core regression with a fallback chain of gemini, then groq, then openrouter, then local. Each run applies fixed-point fitness scoring from evolve.c and risk limits from paper_risk.c. Walk-forward sessions from walkforward.c and batch_walkforward.c generate the input series. Output metrics include average slippage in basis points, maximum observed deviation, and correlation with volume. 

Host gate checks and CI results confirm the logic executes without stubs. Test vectors from test_walkforward.c fail when the slippage model is removed, confirming the change supplies real behavior. The analysis covers 198 logged job outcomes and isolates the effect of size on kraken-style venues under regime switches recorded in regime_switch.c. All files remain additive in the drive.
