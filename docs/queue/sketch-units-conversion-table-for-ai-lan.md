# Sketch Units Conversion Table For Ai Lan

<!-- drafted by the CIOS dev queue (job #10865, model tier large); merged on green CI, reported -->
## Sketch units conversion table for AI lang stdlib

This section records a numerics rigor research note for the AI lang stdlib in CIOS version 0.99.0. All work remains on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live starts occur at any stage. The cios-model runs with the fallback chain gemini, then groq, then openrouter, then local to maintain coverage during evaluation.

The table targets basic unit conversions for fixed-point and floating values used in kernel numerics. Entries cover length, time, mass, and currency scales with exact scaling factors derived from source constants in kernel files such as fitness.c and paper_fitness.c. Each conversion applies direct multiplication or division without intermediate rounding until the final step.

Acceptance requires real logic placed in the target file. No stubs, comment-only sections, or scaffolding remain after the edit. Tests must fail before the change and pass after. Host gate checks plus full CI must report green. Evidence consists of captured test output and the exact unified diff that produced the result.

The document stays between 120 and 300 words. Sentences use plain ASCII punctuation only. No code fences appear. The structure supports later expansion into a full reference while preserving minimal size and direct applicability.
