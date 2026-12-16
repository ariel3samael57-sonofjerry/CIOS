## Paper Kraken: Fitness multi-objective Pareto report

This generator produces paper-only Pareto summaries for multi-objective fitness.
It ranks trade-offs across latency, memory, and accuracy using non-dominated sorting.
Fallback chain: gemini then groq then openrouter then local cios-model.
All runs stay testnet or paper; no mainnet, wallets, or keys.
Output is plain ASCII, 100-450 words, starts with heading, no fences.
Evidence requires failing test without change plus green CI after.
Scheduler favors test_vectors and M milestones for such reports.
Drive writes are additive only.
