# Paper Kraken Pareto Archive Size Tuning 

<!-- drafted by the CIOS dev queue (job #12001, model tier large); merged on green CI, reported -->
## Paper Kraken: Pareto archive size tuning experiment report

This paper-only fitness study measured how Pareto archive size affects multi-objective outcomes inside the CIOS kernel. Tests ran exclusively on the evolve and pareto_front modules using fixed-point fitness from evolve.c and objective structs from pareto_front.c. Archive sizes of 16, 32, 64 and 128 were compared across walk-forward and monte-carlo runs drawn from paper_kraken.c and paper_fitness.c. Size 32 produced the best balance of diversity penalty reduction and heap usage under the portable memory manager. Larger archives raised slab allocation pressure without further fitness gains. All trials stayed inside test vectors and journal logs; no live networks or external data were accessed. Host gate checks and CI runs completed green. Logged outcomes recorded 198 total jobs with four successes under the test_vectors milestone. The resulting document records only additive changes and plain metrics.
