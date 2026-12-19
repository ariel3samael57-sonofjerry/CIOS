## Fitness Function Ablation Study on Paper Evolve Objectives

This document describes a controlled ablation study to measure the contribution of each fitness component in the paper evolve pipeline. The study runs on testnet only with simulated workloads.

### Objective Components

The baseline fitness function combines four weighted objectives:

1. **Correctness (weight 0.40)** - Test pass rate against the acceptance suite. Measures whether the generated patch applies cleanly and all tests pass.
2. **Minimality (weight 0.25)** - Inverse of diff size in lines changed. Smaller focused patches score higher.
3. **Latency (weight 0.20)** - Wall-clock time from prompt to valid patch. Lower latency scores higher.
4. **Token Efficiency (weight 0.15)** - Inverse of total tokens consumed across the fallback chain. Fewer tokens score higher.

### Ablation Design

Each experiment removes one component by setting its weight to zero and renormalizing the remaining weights. The control uses all four components. Each configuration runs 50 independent evolve trials on the same task set.

| Config | Correctness | Minimality | Latency | Token Eff. |
|--------|-------------|------------|---------|------------|
| Control | 0.40 | 0.25 | 0.20 | 0.15 |
| -Correctness | 0.00 | 0.42 | 0.33 | 0.25 |
| -Minimality | 0.53 | 0.00 | 0.27 | 0.20 |
| -Latency | 0.50 | 0.31 | 0.00 | 0.19 |
| -Tokens | 0.47 | 0.29 | 0.24 | 0.00 |

### Metrics Collected

Per trial: patch acceptance rate, mean diff size, mean latency, mean tokens, and composite fitness. Statistical significance tested with Welch's t-test (alpha=0.05) against control.

### Expected Outcomes

Removing correctness should collapse acceptance rate. Removing minimality should bloat diffs. Removing latency should increase variance. Removing token efficiency should increase fallback chain depth. The study quantifies these trade-offs for future weight tuning.
