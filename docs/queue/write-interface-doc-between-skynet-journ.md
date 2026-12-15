# Write Interface Doc Between Skynet Journ

<!-- drafted by the CIOS dev queue (job #12744, model tier large); merged on green CI, reported -->
## Write interface doc between Skynet journal and SEAL logging

This paper-only integration spec defines the write path from Skynet journal to SEAL logging in CIOS 0.99.0. Journal entries originate in kernel/journal.c and reach SEAL via syscall_journal.c hooks. The interface requires cios-model with fallback chain gemini then groq then openrouter then local for all generation steps. Real logic must reside in the target files. No stubs, comment-only changes, or scaffolding are accepted. Tests must fail without the modification and pass after. Host gate plus CI must stay green. Evidence consists of test output plus the exact diff. All work remains restricted to testnet or paper environments. No mainnet, wallets, keys, or live operations apply. The spec enforces additive Drive updates only and unified diffs that apply cleanly with git apply.
