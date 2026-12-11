# Write Paper Only Experiment Log Schema F

<!-- drafted by the CIOS dev queue (job #7305, model tier large); merged on green CI, reported -->
## Paper-Only Experiment Log Schema for CIOS Research Kit

The schema defines structured logging for paper-only experiments in the CIOS research kit aimed at STEM applications. All operations remain restricted to paper or testnet environments with no mainnet access permitted. No real wallets, keys, secrets, or live trading functions are included. The implementation relies on cios-model using a fallback chain of gemini followed by groq, then openrouter, and finally local execution. Real logic must reside in the target file without stubs or comment placeholders. Tests are required to fail in the absence of the change. Both host gate verification and CI must pass with green status. Evidence consists of test output logs together with the unified diff that demonstrates the modification. The schema supports dataset tooling needs while enforcing these constraints throughout development.
