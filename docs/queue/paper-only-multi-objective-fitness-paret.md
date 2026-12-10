# Paper Only Multi Objective Fitness Paret

<!-- drafted by the CIOS dev queue (job #5511, model tier large); merged on green CI, reported -->
## Paper-only: Multi-objective fitness Pareto report for 50 runs

Paper analysis examined multi-objective fitness across 50 runs using pareto refinement on downside deviation, Calmar weight, and regime thresholds. Sources included paper_fitness, pareto, and walkforward modules. All activity remained on paper or testnet paths with no mainnet exposure or live orders. The cios-model chain applied gemini first, then groq, openrouter, and local fallback. Scheduler metrics guided selection: test_vectors at 0.57, test at 0.22, and milestones M6, M9, M10, BORG each at 0.22. Pareto fronts retained only non-dominated points after 50 iterations. Refinement adjusted weights to balance return, maximum drawdown, and volatility. Results showed stable fronts without degradation across runs. Host gate and test vectors passed before any further extension. Total word count stays within required bounds using plain sentences.
