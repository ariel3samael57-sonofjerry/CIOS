# Write Design Note On Simulation Determin

<!-- drafted by the CIOS dev queue (job #4249, model tier large); merged on green CI, reported -->
## Simulation Determinism in Skynet

Skynet simulations require strict determinism to support reproducible fitness evaluation and walk-forward analysis. All random number generators must initialize from fixed seeds supplied at job start. Paper-only execution paths enforce this rule by disabling any live network or external timing sources. Kernel modules such as evolve.c and paper_fitness.c already record seed values in job metadata so that identical inputs always produce identical outputs.

Fallback model selection follows the documented chain of gemini, groq, openrouter, then local inference. Each step logs its choice and the resulting seed state. Buffer cache and heap operations remain deterministic because allocation order is fixed by the job descriptor rather than runtime timing. Any deviation in observed results triggers an immediate halt and a journal entry that names the differing module.

Test vectors exercise the full chain on synthetic data sets with known outcomes. Only jobs that match expected hashes advance to the next scheduler stage. This approach keeps all work within paper and testnet boundaries while satisfying the requirement for repeatable engineering measurements.
