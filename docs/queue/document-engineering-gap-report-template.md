# Document Engineering Gap Report Template

<!-- drafted by the CIOS dev queue (job #14345, model tier large); merged on green CI, reported -->
## Document Engineering Gap Report Template for CIOS Apps

This template guides research on gaps in CIOS application engineering. All work stays on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live starts occur at any stage. Researchers invoke cios-model first, then fall back through gemini, groq, openrouter, and local only when needed. 

The report opens with a clear statement of the target gap. It lists required real logic changes in the affected kernel file, confirms that existing tests fail without those changes, and notes passage of the host gate plus green CI. Evidence consists of captured test output and the exact unified diff that produced the result. 

Each section stays between 120 and 300 words total. Sentences use plain ASCII. The document records only verified outcomes and omits any scaffolding or comment-only edits. Reports close with the measured word count and confirmation that the patch applied cleanly under git apply.
