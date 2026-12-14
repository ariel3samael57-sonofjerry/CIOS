# Paper Kraken Fitness Function Ablation O

<!-- drafted by the CIOS dev queue (job #11225, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness function ablation on indicator subsets

Paper Kraken fitness evaluation runs exclusively on test vectors and historical replay data. The study removes one indicator subset at a time from the composite score defined in kraken_fitness and paper_fitness modules. Subsets include momentum oscillator, Calmar penalty, maximum drawdown, and expected shortfall tail. Each ablation records the change in walk_forward_stability and paper_drawdown_check outcomes across the same return series. All runs stay inside the cios-model fallback chain of gemini, groq, openrouter, then local. No mainnet endpoints, live orders, or wallet material appear at any stage. Results feed the scheduler only when host gate and CI both report green. Evidence consists of the failing test output before the logic change and the minimal unified diff that restores passage. The approach follows additive Drive updates and unified-diff format rules to keep token cost low and avoid repeated junk patches.
