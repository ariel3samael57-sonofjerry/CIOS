# Document Numeric Stability Requirements 

<!-- drafted by the CIOS dev queue (job #14315, model tier large); merged on green CI, reported -->
## Numeric Stability Requirements for CIOS Linear Solvers

CIOS engineering research specifies numeric stability rules for linear solver usage inside fitness, monte carlo, and regime modules. All work stays on paper or testnet. No mainnet, wallets, keys, or live orders are permitted. The cios-model runs with the ordered fallback chain gemini then groq then openrouter then local. Stability rules cover fixed-point error bounds, overflow guards, and perturbation tests that match existing evolve and paper_fitness logic. Real solver checks must reside in the target source so that tests fail without them. Evidence consists of host gate results, CI green logs, and the exact diff that introduced the checks. Documents record acceptance only after these outputs confirm passage. The section limits scope to documented requirements and avoids any executable fragments.
