# Paper History Study Eth Btc Ratio Mean R

<!-- drafted by the CIOS dev queue (job #7136, model tier large); merged on green CI, reported -->
## Paper history study: ETH/BTC ratio mean-reversion episodes

This offline report examines historical episodes where the ETH/BTC ratio exhibited mean-reversion behavior. All work stays limited to paper or testnet settings with no mainnet activity, real wallets, keys, secrets, or live orders permitted. The cios-model processes the study under a fallback chain of gemini, then groq, then openrouter, and local execution last. Past ratio movements show repeated deviations from long-term averages followed by returns to equilibrium, offering data points for robustness checks. CIOS kernel elements such as paper_backtest.c, paper_fitness.c, and monte_carlo routines enable the required simulations. Acceptance depends on actual logic placed in the target, tests that fail without the update, and successful host gate plus CI results. Evidence takes the form of test output logs together with the exact diff that produced the change. The report remains factual and supports only additive documentation updates.
