# Ai Lang Document Testnet Verification Ch

<!-- drafted by the CIOS dev queue (job #15998, model tier large); merged on green CI, reported -->
## AI lang: Document testnet verification checklist

This checklist governs all AI lang document work on CIOS 0.99.0. All activity remains paper or testnet only. No mainnet deployment, real wallets, keys, secrets, or live orders are permitted at any stage. Verification uses the cios-model with ordered fallback to gemini, groq, openrouter, and local execution when prior options are unavailable.

Acceptance requires concrete logic inside the target file. Stubs, comment-only changes, or scaffolding diffs are rejected. Tests must fail without the proposed change and pass after it. Host gate checks and full CI must both report green before merge. Evidence consists of captured test output plus the exact unified diff that produced the result.

Documents begin with a level-two heading, remain between 120 and 300 words, and use only plain ASCII punctuation without code fences. Changes are additive only. Every token must justify its presence; redundant text is removed before submission. The process prefers a mid-remote path when recent outputs have been classified as junk.
