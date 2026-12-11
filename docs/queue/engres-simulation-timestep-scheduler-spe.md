# Engres Simulation Timestep Scheduler Spe

<!-- drafted by the CIOS dev queue (job #8281, model tier large); merged on green CI, reported -->
## ENGRES: Simulation timestep scheduler spec and stub in SEAL

ENGRES adds discrete event stepping to the CIOS kernel for simulation timestep scheduling. The feature targets paper or testnet use only. It excludes mainnet activity, real wallets, keys, secrets, and any start-live commands. Implementation relies on cios-model with the fallback sequence gemini, groq, openrouter, then local execution.

The scheduler supplies real logic inside the target file rather than stubs or comments. Tests must fail without the change and pass after it. Host gate verification plus green CI form the acceptance gate. Evidence consists of test output logs and the exact diff that produced the result.

The addition builds on the existing five-line ENGRES dimensional check in kernel/engres.c. It integrates with the evolve and fitness modules already present in the source tree. All steps remain additive. No files are deleted or overwritten. The document records the spec and the minimal stub placement that satisfies the gate conditions.
