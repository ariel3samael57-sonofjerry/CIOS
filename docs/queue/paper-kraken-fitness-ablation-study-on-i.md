# Paper Kraken Fitness Ablation Study On I

<!-- drafted by the CIOS dev queue (job #4662, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness ablation study on indicator subsets

This document records a paper-only analysis of fitness outcomes when indicator subsets are removed from the Kraken backtest harness. The harness covers 30-day rolling windows and draws on paper fitness routines plus backtest mean-reversion logic. Subsets under test include downside deviation, Calmar-weighted returns, regime ADX thresholds, and Monte Carlo robustness checks. All runs stay inside testnet bounds with no mainnet activity or live orders. Model selection follows the ordered fallback of cios-model, gemini, groq, openrouter, and local. Outcomes update scheduler scores for test_vectors and selected milestones. Every change remains additive, keeps CI green, and avoids any secret material or key exposure. The study produces a minimal, recountable record suitable for later queue review.
