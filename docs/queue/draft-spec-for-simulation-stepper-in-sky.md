# Draft Spec For Simulation Stepper In Sky

<!-- drafted by the CIOS dev queue (job #2985, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper in Skynet with ODE hooks (ENGRES)

This document defines a minimal stepper for advancing simulation states inside Skynet. The stepper exposes ODE hooks that accept current state vectors and return updated values after each fixed time increment. All execution stays limited to paper or testnet runs. No mainnet, real wallets, keys, secrets, or live starts occur.

Primary model selection uses cios-model. On failure the chain falls back to gemini, then groq, then openrouter, then local. State storage reuses patterns from kernel/evolve.c and kernel/learn.c. Buffer management follows kernel/bcache.c allocation rules. Step scheduling consults metrics reported by kernel/queue_monitor.c to stay inside t3.micro load limits.

Changes remain additive only. Every patch must apply cleanly via git apply and pass CI before merge. The design closes identified gaps in STEM simulators while producing the smallest complete implementation.
