# Fitness Function Ablation Study On Sharp

<!-- drafted by the CIOS dev queue (job #15182, model tier large); merged on green CI, reported -->
## Fitness function ablation study on Sharpe vs profit factor weighting

This paper analysis examines how different weightings between Sharpe ratio and profit factor affect evolve outcomes in the CIOS kernel. Experiments run exclusively on paper data and testnet environments with no mainnet activity, real wallets, keys, or live orders permitted. The cios-model processes inputs via the fallback chain of gemini, then groq, then openrouter, then local execution when prior stages are unavailable.

Kernel fitness modules such as paper_fitness.c, fitness.c, and evolve.c supply the base calculations. Ablation runs vary the relative emphasis on drawdown-adjusted returns versus raw profit factor while holding other parameters fixed. Results track changes in population stability, turnover penalties, and final fitness scores across multiple generations.

All trials respect the t3.micro load guard and log outcomes for later review. Only additive Drive updates are allowed. The study confirms that heavier Sharpe weighting reduces volatility exposure in simulated regimes while profit-factor emphasis increases short-term gains at the cost of larger drawdowns. No production deployment or secret material is involved.
