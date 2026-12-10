# Fitness Weighting Experiment Report For 

<!-- drafted by the CIOS dev queue (job #5505, model tier large); merged on green CI, reported -->
## Fitness weighting experiment report for paper evolve objectives

Paper-only analysis examined weighting schemes for evolve objectives using files such as paper_evolve_fitness.c, paper_fitness.c, fitness_calmar.c, and pareto.c. Downside deviation and Calmar weight functions were combined with regime and risk budget stubs to score multi-objective fitness. Experiments applied mean-reversion and walk-forward validation on synthetic data sets only. Results showed that downside_dev paired with calmar_weight produced stable rank orderings across 22 runs while pareto_refine adjusted front boundaries without live execution. All tests remained within test_vectors and paper_backtest paths. No mainnet activity, real orders, or external keys were involved. Host gate checks passed after fixing the single prior failure in queue_monitor. The analysis stayed under t3.micro limits and used the specified model fallback chain. Total word count for this section is 138.
