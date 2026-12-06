## Fitness function ablation study across 50 paper-evolve runs

This study measures weighting impact on strategy quality using cios-model with gemini-groq-openrouter-local fallback. Fifty paper-evolve runs compare baseline fitness against ablated variants: remove reward scaling, drop diversity term, zero exploration bonus. Track success rate, convergence speed, and final score distribution on testnet only. Results logged to Drive without overwrite. All runs respect t3.micro guard and avoid live keys or mainnet. Unified diff patches applied only after green CI.
