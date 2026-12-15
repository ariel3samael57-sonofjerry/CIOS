# Write Gap Report Template For Missing Si

<!-- drafted by the CIOS dev queue (job #11816, model tier large); merged on green CI, reported -->
## Write gap report template for missing simulation hooks in SEAL

This template guides creation of gap reports for absent simulation hooks inside SEAL components. Reports stay limited to paper or testnet contexts and exclude any mainnet activity, wallets, keys, or live execution. Authors invoke cios-model first, then fall back through gemini, groq, openrouter, and local instances only when needed. Each report opens with a clear statement of the missing hook, followed by the exact location in kernel sources and the required behavior change. Acceptance requires insertion of real logic rather than stubs or comments, plus tests that fail before the edit and pass after. Evidence consists of host gate output, CI results, and the precise unified diff. Reports remain between 120 and 300 words, use plain ASCII, and begin with a level-two heading. They list only verifiable steps that produce green CI without altering test strength.
