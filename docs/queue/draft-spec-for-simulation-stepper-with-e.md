# Draft Spec For Simulation Stepper With E

<!-- drafted by the CIOS dev queue (job #7880, model tier large); merged on green CI, reported -->
## Draft spec for simulation stepper with event queue in SEAL

This document outlines a simulation stepper integrated with an event queue for SEAL based STEM tooling research. The stepper advances discrete events in kernel simulation contexts while maintaining strict separation from any live execution paths. All work remains limited to paper or testnet environments with no mainnet access or external credentials involved.

The design centers on a core loop that processes queued events in timestamp order using fixed point arithmetic for reproducibility. Event handlers update simulation state only after validation against predefined fitness and risk metrics drawn from existing kernel modules. Fallback model selection follows the sequence of cios model first then gemini groq openrouter and local as needed for generation stability.

Acceptance requires functional logic embedded directly in the target files rather than placeholder comments. Tests must demonstrate failure prior to the update and pass afterward with host gate verification plus full CI completion. Evidence consists of captured test output paired with the precise diff that introduced the change. The implementation stays additive and respects load limits on constrained hardware.
