# Skynet Document Interface For Simulation

<!-- drafted by the CIOS dev queue (job #9580, model tier large); merged on green CI, reported -->
## Skynet: Document interface for simulation event hooks

The Skynet document interface supplies hooks that register and dispatch simulation events inside the CIOS kernel. These hooks connect observation rings with multi-subscriber notification paths while remaining confined to paper and testnet use. No mainnet activity, real wallets, or live keys are permitted at any stage. Model selection follows the ordered fallback chain of cios-model, then gemini, groq, openrouter, and local execution. Every accepted change must place executable logic directly in the target rather than comments or scaffolding. Tests are required to fail in the absence of the change. Both host gate checks and continuous integration runs must complete with green results. Supporting evidence consists of captured test output together with the exact unified diff that produced the passing state. All modifications stay additive and respect load limits on constrained hardware.
