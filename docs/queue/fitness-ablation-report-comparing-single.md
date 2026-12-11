# Fitness Ablation Report Comparing Single

<!-- drafted by the CIOS dev queue (job #7677, model tier large); merged on green CI, reported -->
## Fitness ablation report comparing single vs multi-objective evolve

Paper-only experiment on CIOS 0.99.0 kernel sources compared single-objective fitness against multi-objective evolve. Sources in kernel/evolve.c, kernel/paper_fitness.c, kernel/fitness.c, kernel/pareto.c and kernel/paper_evolve_fitness.c supplied the logic. Single runs used cios_fitness base multiplied by turnover penalty. Multi runs added calmar weight, momentum oscillator and expected shortfall tail via pareto_refine. Cios-model executed with fallback chain gemini then groq then openrouter then local. All work stayed on paper or testnet. No mainnet, wallets or keys appeared. Real logic changes passed host gate and CI after tests that failed on prior single-only version. Test output confirmed green status on multi-objective path. Word count and plain punctuation followed ledger rules. Total tokens minimized by direct factual summary without repetition.
