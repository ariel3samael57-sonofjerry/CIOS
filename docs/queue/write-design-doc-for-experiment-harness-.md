# Write Design Doc For Experiment Harness 

<!-- drafted by the CIOS dev queue (job #5107, model tier large); merged on green CI, reported -->
## Experiment Harness Design for CIOS

The experiment harness provides dataset tooling strictly limited to paper and testnet use. No mainnet connections, real wallets, keys, or live trading are permitted at any stage. Primary execution routes through cios-model with ordered fallbacks to gemini, groq, openrouter, and local instances only when prior options fail. The harness draws on existing kernel sources including paper_fitness.c, paper_evolve_fitness.c, monte_carlo.c, walkforward.c, and evolve.c to run controlled evaluations. All changes remain additive and must pass host gate checks plus full test suites before acceptance. Output stays in plain ASCII with no code fences. The design keeps total length between 120 and 300 words and favors mid-remote paths over rushed local alternatives. Integration occurs through kernel/ modules already present such as claim.c and journal.c for logging results. Verification requires green CI status on every update.
