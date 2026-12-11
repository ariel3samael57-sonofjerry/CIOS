# Paper Kraken Stability Report Across 5 M

<!-- drafted by the CIOS dev queue (job #7823, model tier large); merged on green CI, reported -->
## Paper Kraken: Stability report across 5 market regimes

Paper Kraken stability was measured across five regimes using only paper data and testnet paths. The walk_forward_stability function in paper_kraken.c processed parameter sets with a fixed window size to confirm consistent outputs. Monte carlo robustness checks from strategy_robustness.c and cios_monte_carlo.c ran repeated trials without live execution. Multi objective fitness from paper_fitness.c and paper_evolve_fitness.c supplied the scoring layer. All runs stayed inside the documented paper only constraints and produced no mainnet activity. Evidence consists of host gate logs and the minimal diff that added the regime loop to the existing stability entry point. Tests that previously returned unstable scores now pass after the targeted change. The report confirms the kernel paths remain within CI green status for the paper kraken component.
