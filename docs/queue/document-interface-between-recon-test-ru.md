# Document Interface Between Recon Test Ru

<!-- drafted by the CIOS dev queue (job #13855, model tier large); merged on green CI, reported -->
## Interface Between Recon Test Runner and Journal Hook

The Recon test runner connects to the journal hook through the syscall journal path in the kernel. This link records test outcomes for paper or testnet runs only. The runner calls into journal logging functions to store results from fitness checks and regime filters. No mainnet activity occurs at any point. Integration uses the cios-model with a fallback chain of gemini followed by groq then openrouter and finally local execution. Real logic must exist in the target files so that tests fail without the change. Host gate checks and CI must both pass before merge. Evidence consists of test output logs plus the exact diff that produced the passing state. All steps remain additive and respect the load guard on t3.micro instances. The interface avoids any live keys or external trading endpoints.
