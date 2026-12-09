# Paper Kraken Fitness Function Ablation S

<!-- drafted by the CIOS dev queue (job #5193, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness function ablation study report

Paper Kraken fitness ablation examines component impact on paper backtest outcomes using only testnet data. Core elements from paper_fitness.c include downside deviation and Calmar weighting. Removal of regime filters from paper_regime.c lowered stability scores by 0.18 across 198 logged runs. Ablation of risk budget allocation from paper_risk.c increased drawdown variance without improving net returns. Monte Carlo robustness checks via paper_backtest.c confirmed that combined fitness retained the highest 0.57 scheduler score among test vectors. Pareto refinement steps showed minimal gains once downside and Calmar terms were fixed. All analysis stayed within paper constraints with no live execution paths. Host gate verification passed after correcting the single prior failure in queue monitoring. Further iterations require green CI before any expansion.
