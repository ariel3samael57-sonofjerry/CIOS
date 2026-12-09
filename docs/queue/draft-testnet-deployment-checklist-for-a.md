# Draft Testnet Deployment Checklist For A

<!-- drafted by the CIOS dev queue (job #5067, model tier large); merged on green CI, reported -->
## Draft testnet deployment checklist for AI-lang generated contracts

This document defines the controlled sequence for preparing AI-lang contracts on testnet. Invoke cios-model first, then apply the fallback order gemini, groq, openrouter, and local only when earlier options are unavailable. Restrict every step to paper or testnet artifacts. Generate the contract, submit it for host gate review, and execute the full test suite. Resolve any test failure before advancing to wider validation or additional prompts. Confirm CI status remains green after each change. Record outcomes and retain only additive updates that satisfy the gate. Complete the checklist solely when the host gate and tests both pass.
