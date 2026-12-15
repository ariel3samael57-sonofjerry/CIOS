# Write Design Doc For Units Aware Calcula

<!-- drafted by the CIOS dev queue (job #13012, model tier large); merged on green CI, reported -->
## Units-Aware Calculator Design for AI Lang Engineering App

The units-aware calculator provides dimension and unit tracking for numeric operations inside AI lang contracts. It supports base units for length, mass, time, and currency along with derived combinations. All arithmetic preserves unit consistency and rejects mismatched operations at evaluation time. The implementation runs only on paper or testnet environments with no mainnet access, real wallets, keys, or live orders permitted. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local execution when prior options are unavailable. Acceptance requires executable logic that produces correct results, tests that fail in the absence of the change, and passage through host gate plus CI checks. Evidence consists of recorded test output and the corresponding unified diff. The design keeps changes minimal, additive, and free of redundant scaffolding or comment-only placeholders.
