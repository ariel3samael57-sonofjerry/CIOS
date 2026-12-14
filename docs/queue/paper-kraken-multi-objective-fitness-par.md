# Paper Kraken Multi Objective Fitness Par

<!-- drafted by the CIOS dev queue (job #11215, model tier large); merged on green CI, reported -->
## Paper Kraken: Multi-objective fitness Pareto front study

Paper Kraken performs evolve analysis on fitness metrics drawn from kernel sources such as evolve.c, pareto_front.c, paper_evolve_fitness.c, and fitness files. The study applies multi-objective selection across profit factor, drawdown, and regime stability using only paper or testnet data. No mainnet activity, wallets, keys, or live orders occur at any stage.

The workflow invokes cios-model with the ordered fallback gemini, groq, openrouter, then local. Real logic resides in the target modules. Tests must fail without the applied change. Host gate checks and CI must both report green before any merge. Evidence consists of captured test output together with the exact diff that produced the result.

All steps remain additive. Changes stay inside documented kernel paths. The analysis records outcomes from 198 prior jobs, noting the single test_vectors success and the three smart-contract successes. Scheduler scores guide selection of test_vectors and milestone targets. Output stays within 120 to 300 words, uses plain ASCII, and contains no code fences.
