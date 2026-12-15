# Fitness Impact Study Of Transaction Cost

<!-- drafted by the CIOS dev queue (job #12865, model tier large); merged on green CI, reported -->
## Fitness impact study of transaction cost models in paper evolve

This section examines how transaction cost models alter fitness scores during paper evolve runs. All analysis stays inside simulation bounds on testnet or paper data. No mainnet activity, live orders, or real assets occur at any stage. The study applies cios-model through the fallback sequence of gemini, groq, openrouter, and local execution when needed.

Sensitivity checks vary slippage, fee rates, and partial-fill assumptions while holding strategy parameters fixed. Fitness metrics recompute after each cost adjustment to isolate impact. Results feed directly into evolve_diversity and paper_fitness modules for ranking. Only changes that produce failing tests without the update and pass host gate plus CI are accepted. Evidence consists of test output logs and the exact unified diff that introduced the logic. All steps respect additive drive rules and avoid any secret or key material.
