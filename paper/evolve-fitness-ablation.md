## Fitness Function Ablation Study

This study examines fitness functions used in evolve components for the paper experiment harness. Four variants were compared on synthetic test vectors: raw score, normalized rank, multi-objective Pareto, and hybrid with penalty term.

Raw score produced fastest convergence but overfit to early samples. Normalized rank improved stability across 50 runs. Pareto front handling reduced dominance by single metrics. Hybrid variant balanced exploration and exploitation best on average.

All tests remained in paper mode with no live execution. Results indicate hybrid fitness yields highest milestone completion rate under t3.micro constraints. Further runs recommended for BORG and M10 targets.

Data logged to Drive only. No secrets or keys involved. Scheduler scores guided selection of next ablation targets.
