# Write Design Note For Cios Language Base

<!-- drafted by the CIOS dev queue (job #10817, model tier large); merged on green CI, reported -->
## Write design note for CIOS-language-based STEM calculator kit

The CIOS-language-based STEM calculator kit supplies required numerics and units features for kernel-side evaluation. All operations remain paper or testnet only. No mainnet activity, real wallets, keys, secrets, or start-live commands are permitted. The implementation routes through cios-model with the fallback chain gemini, then groq, then openrouter, then local. Real logic resides in the target file. No stubs, comment-only sections, or scaffolding diffs are accepted. Tests must fail without the change and pass after it. Host gate and CI must both report green. Evidence consists of captured test output plus the exact unified diff that produced the result. The design keeps every token minimal, applies only additive Drive updates, and ensures the patch applies cleanly with git apply. Changes target kernel/ sources in freestanding C11 and avoid any workflow weakening.
