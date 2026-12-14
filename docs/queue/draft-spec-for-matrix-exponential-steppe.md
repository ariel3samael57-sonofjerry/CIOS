# Draft Spec For Matrix Exponential Steppe

<!-- drafted by the CIOS dev queue (job #10799, model tier large); merged on green CI, reported -->
## Draft spec for matrix exponential stepper in SEAL simulation lib

This document defines requirements for a matrix exponential stepper to support future ODE solvers in the SEAL simulation library. All work remains restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live trading is permitted at any stage. Implementation uses the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution only when prior options are unavailable.

The stepper must contain real logic that computes matrix exponentials for state transitions. Placeholder comments, empty functions, or scaffolding changes are rejected. Tests must be written so they fail without the stepper change and pass once the logic is present. Evidence consists of passing test output plus a unified diff that applies cleanly via git apply. Host gate checks and full CI must both report green before any merge.

The design favors additive changes only. Existing files receive minimal targeted edits. Remote model paths are preferred over local shortcuts to reduce risk of repeated junk output. The resulting document stays within 120 to 300 words and uses only plain ASCII punctuation.
