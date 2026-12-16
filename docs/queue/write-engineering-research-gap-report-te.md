# Write Engineering Research Gap Report Te

<!-- drafted by the CIOS dev queue (job #10222, model tier large); merged on green CI, reported -->
## Engineering Research Gap Report Template for Apps

This template guides filing of research gaps identified in CIOS applications. It operates strictly on paper or testnet environments with no mainnet activity, real wallets, keys, secrets, or live starts permitted. Reports begin by selecting cios-model and applying the fallback sequence of gemini, groq, openrouter, then local execution only when prior options are unavailable.

Each report must contain a clear gap statement, the affected application component, and a proposed minimal change. Acceptance requires real logic added to the target file, not stubs or comments. Tests must fail without the change and pass after it. Host gate checks and full CI must both report green status. Evidence consists of captured test output plus the exact unified diff that produced the result.

Reports stay between 120 and 300 words, open with a level-two heading, and use only plain ASCII punctuation. No code fences appear. The process favors a mid-tier remote model path over immediate local fallback to reduce junk-patch occurrences. All entries remain additive and reference only existing kernel sources.

<!-- drafted by the CIOS dev queue (job #13487, model tier large); merged on green CI, reported -->
## Engineering Research Gap Report Template for CIOS Apps

This template standardizes reports that close gaps in language features for CIOS kernel applications. All work remains on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Reports invoke cios-model first, then fall back through gemini, groq, openrouter, and local execution only when prior steps fail.

Each report opens with a precise gap statement, followed by the minimal change required in the target file. Real logic must replace any prior stub, comment, or scaffold. A failing test must exist before the edit; the same test must pass after. Host gate checks and full CI must both return green. Evidence consists of the exact test output before and after plus the unified diff that produced the result.

Reports stay between 120 and 300 words, begin with a level-two heading, and use only plain ASCII punctuation. No code fences appear. The document records the model chain used, the test command, and the final gate status. Only additive edits to the report file itself are allowed.
