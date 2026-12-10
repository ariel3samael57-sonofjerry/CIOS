# Engres Spec For Simulation Scheduler In 

<!-- drafted by the CIOS dev queue (job #5704, model tier large); merged on green CI, reported -->
## ENGRES: Spec for simulation scheduler in Skynet

The simulation scheduler in Skynet manages job dispatch for paper and testnet workloads only. It selects execution paths through a defined fallback chain that starts with cios-model and continues through gemini, groq, openrouter, and local instances when earlier options fail. Dispatch logic draws from recorded outcomes in test vectors, fitness scores, and regime data already present in the kernel sources. Every proposed adjustment must clear host gate checks and associated tests before any further rollout occurs. Updates remain additive and target scheduler related files such as sched.c and evolve.c without altering live execution paths. Validation steps include repeated monte carlo runs and walk forward checks to confirm stability. The scheduler records each result in journal entries and avoids any reference to mainnet addresses or external keys. This structure ensures controlled iteration while respecting load limits on available hardware.
