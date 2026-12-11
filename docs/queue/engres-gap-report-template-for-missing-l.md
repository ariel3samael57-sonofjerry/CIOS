# Engres Gap Report Template For Missing L

<!-- drafted by the CIOS dev queue (job #6879, model tier large); merged on green CI, reported -->
## ENGRES: Gap report template for missing linalg ops

This template guides filing of gaps in linear algebra operations within the ENGRES dimensional check module. Reports originate from the engineering calculator app and remain restricted to paper or testnet environments. No mainnet activity, wallets, keys, secrets, or live starts are permitted. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, then local.

Each report must identify the precise missing operation, supply a minimal reproduction case, and state the expected dimensional outcome. Acceptance requires insertion of real logic into the target file, not stubs or comments. Tests must fail before the change and pass after it. Host gate verification plus green CI serve as final evidence, accompanied by test output and the exact diff.

Reports stay factual and limited to 300 words. They reference only existing kernel sources such as engres.c and avoid any new file creation unless the addition is small and necessary. The process favors the next remote in the chain on timeout rather than extension of a single call. All entries record the filing date and originating app version for traceability.
