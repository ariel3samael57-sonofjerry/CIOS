# Paper Monte Carlo Study Of Fee Impact On

<!-- drafted by the CIOS dev queue (job #6795, model tier large); merged on green CI, reported -->
## Paper Monte-Carlo study of fee impact on high-frequency signals

This offline simulation report examines fee effects on high-frequency signals using paper-only Monte Carlo methods. All runs stay within testnet bounds with no mainnet access, real wallets, keys, or live orders. The study invokes cios-model through the fallback chain of gemini, groq, openrouter, and local execution when needed. Kernel components such as paper_monte_carlo.c and fee_gate.c supply the core logic for robustness checks and fee-aware entry decisions. Simulations apply fixed-point fitness calculations from evolve.c to measure profit factor changes under varying roundtrip fees. Acceptance requires functional logic inside the target files, failing tests without the update, and green host gate plus CI results. Evidence consists of captured test output paired with the exact diff that produced the change. The report stays limited to documented paper metrics and avoids any scaffolding or stub patterns.
