# Draft Spec For Simulation Timestep Api I

<!-- drafted by the CIOS dev queue (job #3021, model tier large); merged on green CI, reported -->
## Draft spec for simulation timestep API in SEAL

This section presents a draft specification for the simulation timestep API inside the SEAL component of CIOS version 0.99.0. The API closes identified capability gaps for future engineering applications while remaining restricted to paper or testnet use. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The interface supplies a minimal set of calls to advance discrete simulation states, record outcomes, and apply fitness measures drawn from existing modules such as paper_evolve_fitness.c and monte_carlo.c. Each timestep must honor the t3.micro load guard and avoid concurrent inference. Changes follow additive-only rules for Drive files and must be delivered as recountable unified diffs that apply cleanly with git apply.

Model selection uses the prescribed fallback chain of cios-model, gemini, groq, openrouter, and local. All validation routes through doc_target_validate.c. The design favors the smallest complete solution, green CI status before any merge, and reuse of proven kernel patterns from evolve.c and fitness_calmar.c. Scheduler priority favors test_vectors and milestone targets M6, M9, and M10.
