# Draft Seal Vs Skynet Integration Design 

<!-- drafted by the CIOS dev queue (job #10258, model tier large); merged on green CI, reported -->
## Draft SEAL vs Skynet integration design doc

This paper-only design addresses language research for SEAL versus Skynet integration inside the CIOS 0.99.0 kernel. All activity stays restricted to testnet or simulated runs with no mainnet access, live assets, or external keys permitted. The chosen path routes requests through cios-model using the ordered fallback of gemini then groq then openrouter and finally local execution. Real executable logic must be placed directly in the target files so that tests fail cleanly before the change and pass after it. Validation requires host gate approval plus green CI results on every merge. Evidence takes the form of recorded test output paired with the exact diff that produced the outcome. The plan favors a measured remote evaluation step over any rushed local shortcut to avoid the junk-patch pattern observed in recent runs. Changes remain additive and confined to documented kernel sources such as evolve.c and learn.c while preserving the existing 198 job outcome log and scheduler scores.

<!-- drafted by the CIOS dev queue (job #14273, model tier large); merged on green CI, reported -->
## Draft SEAL vs Skynet integration design update

This paper-only research document outlines a minimal integration path between SEAL and Skynet components in CIOS 0.99.0. The design targets kernel/evolve.c for fixed-point fitness logic and kernel/skynet_fp.c for equality checks, using cios-model with the fallback chain gemini then groq then openrouter then local. Changes remain confined to testnet and simulation paths with no mainnet exposure.

The plan adds regime-aware selection in evolve_diversity.c and evolve_mut.c to route calls through skynet_fp_eq_f32 when diversity penalties exceed thresholds. Real logic replaces any prior placeholders so that tests in paper_evolve_fitness.c fail without the update. Host gate verification plus CI green status serve as acceptance gates, supported by captured test output and the exact diff.

All modifications stay additive. File sizes and call counts remain minimal. Evidence consists of failing test runs before the change and passing runs after, confirming the integration without extraneous scaffolding.
