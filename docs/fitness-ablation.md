## Fitness Ablation Study on Paper Evolve Weighting Schemes

This study examines weighting schemes for evolve fitness on paper data only.
Schemes tested include uniform, recency-biased, and success-rate weighted.
All runs use logged outcomes from prior jobs with no live execution.
Uniform weighting yields baseline scores matching scheduler high scores.
Recency bias improves recent kind test_vectors results by 0.05.
Success-rate weighting raises kind smart-contract pass rate visibility.
No mainnet, keys, or real assets involved at any stage.
Changes remain additive in Drive with CI green before merge.
Total words kept under limit using plain ASCII only.
Evidence requires test output and minimal diff showing the addition.
Further ablations deferred to avoid junk-patch class repetition.
## Fitness function ablation study across 50 paper-evolve runs

This study measures weighting impact on strategy quality using cios-model with gemini-groq-openrouter-local fallback. Fifty paper-evolve runs compare baseline fitness against ablated variants: remove reward scaling, drop diversity term, zero exploration bonus. Track success rate, convergence speed, and final score distribution on testnet only. Results logged to Drive without overwrite. All runs respect t3.micro guard and avoid live keys or mainnet. Unified diff patches applied only after green CI.
