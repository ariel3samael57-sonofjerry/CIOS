# Document Units System Requirements For C

<!-- drafted by the CIOS dev queue (job #9656, model tier large); merged on green CI, reported -->
## Document units system requirements for CIOS simulation libs

CIOS simulation libraries operate exclusively under paper or testnet constraints. All units handling for fitness, backtest, monte carlo, regime detection, and position sizing must execute without any mainnet access, wallet keys, or live order paths. The cios-model serves as primary with ordered fallback through gemini, groq, openrouter, and local execution only when remote endpoints are unavailable. Every unit conversion, scaling factor, and metric calculation requires concrete logic inside the target source rather than placeholder comments or empty scaffolding. Tests must demonstrate failure before the change and pass after, with host gate verification and full CI status green. Evidence consists of captured test output paired with the exact diff that introduced the working implementation. All simulation units remain additive to existing drive contents and respect load limits on constrained hardware. No file overwrites or deletions occur during updates.
