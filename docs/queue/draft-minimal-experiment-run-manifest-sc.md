# Draft Minimal Experiment Run Manifest Sc

<!-- drafted by the CIOS dev queue (job #4190, model tier large); merged on green CI, reported -->
## Draft minimal experiment-run manifest schema for CIOS research kit

This section defines the minimal schema for experiment run manifests that govern dataset and simulation jobs in the CIOS research kit. All activity stays limited to paper or testnet settings. No mainnet access, real wallets, keys, secrets, or live order execution is allowed. Tooling follows a fixed contract that invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only when earlier stages are unavailable. Manifest entries record job identifiers, input hashes drawn from patterns in colab_ingest.c, and result metrics produced by paper_backtest.c or paper_evolve_fitness.c. References to evolve.c, strategy_robustness.c, and monte_carlo.c supply the simulation logic while remaining strictly additive. Validation reuses checks similar to those in doc_target_validate.c. Every manifest stays within the 100-450 word bound, uses plain ASCII, and avoids any fenced content so that later review can apply directly without reformatting.
