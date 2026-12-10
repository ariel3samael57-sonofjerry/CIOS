# Draft Gap Report For Missing Fixed Point

<!-- drafted by the CIOS dev queue (job #5735, model tier large); merged on green CI, reported -->
## Draft gap report for missing fixed-point trig in Skynet (ENGRES)

Engineering review of kernel/engres.c and related fitness modules shows absence of fixed-point sine, cosine, and arctan routines required for stable simulation loops. Current floating-point paths conflict with freestanding C11 constraints and t3.micro load limits. The gap blocks deterministic paper backtests and testnet validation runs that depend on ENGRES dimensional checks.

Plan calls for cios-model evaluation first, followed by gemini, groq, openrouter, and local fallback only if prior stages fail host gate. Any addition must remain additive, pass existing tests, and avoid new runtime overhead. No mainnet, live orders, or external keys are involved. Scope stays limited to paper or testnet artifacts. Implementation will target minimal unified diff that integrates with kernel/paper_fitness.c and kernel/evolve.c without altering scheduler or memory paths. Verification requires full CI green before merge.
