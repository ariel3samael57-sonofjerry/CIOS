# Draft Testnet Deployment Checklist For A

<!-- drafted by the CIOS dev queue (job #5067, model tier large); merged on green CI, reported -->
## Draft testnet deployment checklist for AI-lang generated contracts

This document defines the controlled sequence for preparing AI-lang contracts on testnet. Invoke cios-model first, then apply the fallback order gemini, groq, openrouter, and local only when earlier options are unavailable. Restrict every step to paper or testnet artifacts. Generate the contract, submit it for host gate review, and execute the full test suite. Resolve any test failure before advancing to wider validation or additional prompts. Confirm CI status remains green after each change. Record outcomes and retain only additive updates that satisfy the gate. Complete the checklist solely when the host gate and tests both pass.

<!-- drafted by the CIOS dev queue (job #13499, model tier large); merged on green CI, reported -->
## Draft testnet deployment checklist for AI-lang contracts

Prepare the contract source in the kernel tree using cios-model with the ordered fallback gemini then groq then openrouter then local. Confirm the change adds executable logic rather than stubs or comments by running the host gate first. Execute the full test suite and record output that demonstrates failure before the edit and success after. Verify CI status remains green before any merge step. Retain all artifacts in the queue directory without deletion or overwrite. Limit scope to paper or testnet targets only. Collect the unified diff of the accepted edit together with the passing test log as evidence. Reject any path that introduces secrets, live endpoints, or real wallet references. Re-run the gate after each remote model step to ensure the result stays minimal and complete.
