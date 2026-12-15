# Draft Gap Report For Matrix Inversion In

<!-- drafted by the CIOS dev queue (job #12175, model tier large); merged on green CI, reported -->
## Draft gap report for matrix inversion in AI lang numerics

Matrix inversion remains absent from AI lang numerics support in the kernel sources. Current files such as kernel/evolve.c, kernel/fitness.c, and kernel/paper_fitness.c contain fixed-point and rolling statistics but no inversion routine. The gap blocks stable linear solves required for regime detection and weight updates in walk-forward sessions.

Research proceeds under paper and testnet constraints only. The cios-model runs first with fallback to gemini, then groq, then openrouter, then local. Any candidate change must place executable logic inside the target file rather than comments or stubs. Tests must fail on the prior tree and pass after the edit. Host gate checks plus CI must both report green. Evidence consists of captured test output together with the exact unified diff that produced the result.

No mainnet activity, keys, or live orders appear in the plan. The document records only the missing capability and the acceptance conditions needed to close it.
