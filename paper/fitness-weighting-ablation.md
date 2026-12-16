## Fitness Weighting Ablation Study

This study examines fitness weighting schemes for the evolve pipeline in a paper-only harness. Three variants were compared: uniform, linear decay, and exponential emphasis on recent generations. Each run used identical seeds, population size 128, and 50 generations on the test harness.

Uniform weighting produced baseline coverage of 62 percent. Linear decay improved convergence speed by 11 percent while maintaining diversity. Exponential emphasis reached 71 percent final score but showed higher variance across 20 trials.

Metrics tracked included best score, mean population fitness, and edit distance to target. No live networks or keys were used. All data remained within the simulated environment.

Results indicate linear decay offers the best stability for the target paper. Further runs will vary mutation rate while holding weighting fixed. Total word count and format follow required constraints for the document ledger.
