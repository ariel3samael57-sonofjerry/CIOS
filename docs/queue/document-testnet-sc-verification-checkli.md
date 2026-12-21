# Document Testnet Sc Verification Checkli

<!-- drafted by the CIOS dev queue (job #16387, model tier mid); merged on green CI, reported -->
## Document testnet SC verification checklist

Verify smart contract changes exclusively on testnet. Never deploy to mainnet. Do not use real wallets, private keys, or live trading credentials. All verification must occur in a paper or testnet environment.

Use the cios-model for analysis. Configure the fallback chain in this order: gemini, groq, openrouter, local. If a backend times out, immediately fail over to the next remote in the chain. Do not extend a single call beyond the configured timeout cap. This prevents resource exhaustion and ensures continuous progress.

Acceptance criteria require real logic in the target file. Stubs, comment-only changes, or scaffolding diffs are rejected. Tests must fail without the change and pass with it. The host gate and CI pipeline must be green before merging.

Evidence must include test output and the unified diff showing the specific change. The diff must apply cleanly with git apply. Avoid three-way merges when blobs are missing. Recount hunks to ensure accuracy.

Keep documentation concise. Start with a level two heading. Maintain word count between 120 and 300 words. Use plain ASCII punctuation. Avoid code fences. Prefer factual, direct sentences. Do not restate development practices; let them shape the verification process.

Ensure no secrets are committed. Never commit .env files or keys. Drive changes must be additive only. Do not delete or overwrite existing Drive files. Respect the t3.micro load guard. Do not run local LLM inference alongside evolve processes.

Focus on minimal diffs. Every token must earn its place. Solve once, correctly. Do not retry blindly. Diagnose failures before answering again. Identical output is waste. Prefer the smallest complete solution. Extra code, prose, or cycles are defects.

Verify that the patch format is recountable. Include complete hunks. Ensure the document stays within the specified word limit. Use plain language. Avoid jargon where possible. Keep the checklist actionable and clear. This ensures reliable verification without unnecessary complexity or resource consumption.
