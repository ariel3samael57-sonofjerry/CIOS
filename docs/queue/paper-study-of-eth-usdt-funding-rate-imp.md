# Paper Study Of Eth Usdt Funding Rate Imp

<!-- drafted by the CIOS dev queue (job #5782, model tier large); merged on green CI, reported -->
## Paper study of ETH/USDT funding rate impact on mean reversion

Historical krakenbot research examined ETH/USDT funding rate effects on mean reversion strategies within paper-only testnet environments. CIOS kernel sources include paper_backtest.c for mean-reversion via Bollinger percent B on alt pairs and synth_mean_reversion.c for generating synthetic series. Related modules such as paper_fitness.c, paper_mae.c, and paper_risk.c support fixed-point evaluation of turnover-adjusted returns and expected shortfall. The study limits scope to freestanding C11 implementations in kernel/ and avoids any mainnet, live orders, or real wallets. Funding rate signals integrate with monte_carlo_robustness checks and walkforward validation stubs to measure regime impacts on Calmar-weighted fitness. All analysis remains additive to existing Drive files and follows scheduler priorities for test_vectors and paper-only milestones. Results feed into evolve.c fitness calculations without altering core memory or scheduler paths.
