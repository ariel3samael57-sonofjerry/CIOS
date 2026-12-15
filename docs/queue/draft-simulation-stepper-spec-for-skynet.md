# Draft Simulation Stepper Spec For Skynet

<!-- drafted by the CIOS dev queue (job #12255, model tier large); merged on green CI, reported -->
## Draft simulation stepper spec for Skynet ENGRES

This section defines a stepping feature for simulation control in Skynet ENGRES. The feature advances discrete time steps in paper or testnet runs only. Future simulations exercise the stepper to sequence events without live execution paths. All activity stays restricted to test environments with no mainnet access, no wallet operations, and no secret material.

Implementation uses cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local. The stepper logic resides in the target module as executable code rather than placeholders. Tests must fail on the prior version and pass after the update. Host gate checks and full CI must report green status. Evidence consists of captured test output plus the exact unified diff that produced the passing state.

The design keeps changes minimal and additive. Only the stepper and its direct test coverage receive updates. No unrelated files or scaffolding appear in the patch. The resulting document records the acceptance data and the verified diff for later reference.
