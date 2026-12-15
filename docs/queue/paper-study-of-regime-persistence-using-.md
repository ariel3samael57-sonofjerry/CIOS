# Paper Study Of Regime Persistence Using 

<!-- drafted by the CIOS dev queue (job #6134, model tier large); merged on green CI, reported -->
## Paper study of regime persistence using hidden Markov models

This report examines regime persistence patterns from public datasets within the CIOS kernel. Focus remains on paper_regime.c and walk_regime.c for threshold detection via ADX values. Hidden Markov models capture state transitions during testnet runs only. Observed patterns show average persistence of 15 to 45 periods under low volatility. Integration with paper_fitness.c supplies base fitness scores adjusted for turnover. Monte_carlo.c runs provide robustness checks across multiple trials. All work stays in paper and testnet settings with no mainnet activity. Walkforward_anchor.c supplies date-based scheduling for validation sequences. Results indicate higher detection stability when HMM logic augments existing regime stubs. Evidence consists of test outputs and unified diffs that pass host gate plus CI. Updates require green CI status before merge. The study avoids any live orders or real wallets.
