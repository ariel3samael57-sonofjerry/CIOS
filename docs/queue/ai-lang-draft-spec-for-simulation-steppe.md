# Ai Lang Draft Spec For Simulation Steppe

<!-- drafted by the CIOS dev queue (job #9181, model tier large); merged on green CI, reported -->
## AI lang simulation stepper primitive

The simulation stepper primitive provides a paper-only language feature for hardware simulators in EDA tools. It advances discrete event models step by step using fixed-point arithmetic and deterministic scheduling. The feature integrates with CIOS kernel primitives for memory and timing without external dependencies. Implementation occurs in the AI lang layer with fallback to gemini, groq, openrouter, then local cios-model execution. Real logic must reside in the target module so that tests fail when the stepper is absent. Acceptance requires host gate verification, CI green status, and evidence from test output plus the applied diff. All work remains restricted to testnet or paper environments. No mainnet activity, wallets, keys, or live operations are permitted. The stepper supports regime detection and walk-forward validation for simulator stability. Documentation covers only the interface and expected behavior.
