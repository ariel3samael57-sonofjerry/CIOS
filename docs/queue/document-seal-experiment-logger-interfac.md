# Document Seal Experiment Logger Interfac

<!-- drafted by the CIOS dev queue (job #16433, model tier mid); merged on green CI, reported -->
## Document SEAL experiment logger interface contract

The SEAL experiment logger interface contract defines paper-only recording of kernel experiment outcomes for CIOS version 0.99.0. All activity remains restricted to testnet or simulated runs. No mainnet access, wallets, keys, secrets, or live operations are allowed at any point.

The contract covers entry points in evolve.c, paper_fitness.c, and related fitness modules for capturing job results, multi-objective scores, drawdown values, and regime data. Model selection follows the cios-model chain with ordered fallback to gemini, then groq, then openrouter, and local execution only after prior options exhaust.

Real functional logic must reside in the target files. Tests are required to fail before the change and pass after it. Host gate checks plus full CI must both report green status. Evidence consists of the actual test output and the unified diff that produced the working implementation. All updates stay additive and respect load limits on the host.
