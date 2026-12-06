# Draft Spec For Simulation Stepper In Ai 

<!-- drafted by the CIOS dev queue (job #2185, model tier mid); merged on green CI, reported -->
## Draft spec for simulation stepper in AI lang

The simulation stepper supplies a time-step API exercised by simulators running inside the AI language. Each step advances simulated state by a fixed interval and returns updated observations through defined hooks. Simulators call the API in sequence to evolve models while remaining isolated from any external networks. All activity stays limited to paper or testnet settings. No mainnet access, real wallets, keys, secrets, or live starts occur at any point.

Execution begins with cios-model. Failures trigger the fallback chain of gemini, then groq, then openrouter, and finally a local instance. The design keeps every change additive, requires green CI before merges, and produces only minimal unified diffs that apply cleanly. Focus remains on portable kernel elements and avoids redundant expansions or local inference loads. Outcome logs feed into scheduler scoring, with emphasis on test vector results that have shown the highest historical success rate.
