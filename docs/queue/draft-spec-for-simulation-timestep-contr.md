# Draft Spec For Simulation Timestep Contr

<!-- drafted by the CIOS dev queue (job #13745, model tier large); merged on green CI, reported -->
## Draft spec for simulation timestep control in Skynet

This section defines deterministic timestep control for Skynet simulation runs. All work remains paper-only research on testnet or local hosts. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The control mechanism supplies a fixed step size and sequence counter to the evolve and fitness modules. Each step advances the internal state machine exactly once, allowing reproducible walk-forward sessions and Monte Carlo trials. The interface accepts an integer timestep value and returns the updated simulation clock without side effects on external resources.

Fallback model selection follows the chain cios-model, then gemini, groq, openrouter, and local. Every accepted change must place real logic inside the target file. Stubs, comments, or scaffolding are rejected. Tests must fail before the edit and pass after it. Host gate checks and CI must both report green. Evidence consists of captured test output together with the exact unified diff that produced the result.

The design keeps total output minimal and avoids redundant calls. Changes are additive only and must apply cleanly through git apply.
