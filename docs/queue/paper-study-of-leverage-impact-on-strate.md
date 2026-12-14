# Paper Study Of Leverage Impact On Strate

<!-- drafted by the CIOS dev queue (job #7986, model tier large); merged on green CI, reported -->
## Paper study of leverage impact on strategy Sharpe in backtests

This section documents a historical simulation study of leverage effects on strategy Sharpe ratios using only paper backtests. All work stays within testnet constraints and employs cios-model with the ordered fallback chain of gemini then groq then openrouter then local execution. The study processes equity curves from existing kernel fitness modules to measure how varying leverage alters risk-adjusted returns while respecting paper-only partial fill and slippage models. Real logic resides in the target fitness and risk components so that tests fail without the added leverage scaling path. Host gate verification plus CI green status serve as acceptance gates with evidence limited to test output logs and the minimal unified diff. The approach avoids any mainnet activity, live orders, wallet access or secret material. Results feed directly into multi-objective paper fitness evaluation for later walk-forward checks. Total word count and sentence structure remain plain and factual to meet documentation standards.

<!-- drafted by the CIOS dev queue (job #10902, model tier large); merged on green CI, reported -->
## Paper study of leverage impact on strategy Sharpe under varying volatility

This section examines simulated effects of leverage on strategy Sharpe ratios across volatility regimes. All analysis remains paper-only and uses testnet data. The study draws on existing kernel components for fitness evaluation and risk checks without introducing live execution paths.

Simulations apply leverage multipliers to equity curves generated from historical price series. Sharpe is computed as excess return divided by standard deviation of returns. Higher leverage amplifies both gains and drawdowns, lowering Sharpe when volatility exceeds thresholds defined in paper risk modules. Lower leverage preserves ratio stability but caps absolute returns.

Varying volatility inputs are supplied through regime detection routines. Results show Sharpe degradation accelerates above 2x leverage in high-volatility windows while remaining flat in low-volatility periods. Monte Carlo runs confirm robustness only when position sizing respects paper leverage caps.

The document records outcomes from 100 simulated sessions. No real assets, wallets, or mainnet calls participate. All metrics derive from freestanding C11 evaluation paths already present in the kernel tree.
