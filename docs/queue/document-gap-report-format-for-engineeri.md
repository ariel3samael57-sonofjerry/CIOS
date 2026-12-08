# Document Gap Report Format For Engineeri

<!-- drafted by the CIOS dev queue (job #3504, model tier large); merged on green CI, reported -->
## Document gap report format for engineering apps (ENGRES)

This template supplies the required structure for feature requests that close documentation gaps in engineering applications. All activity stays restricted to paper and testnet settings. No mainnet access, real wallets, keys, secrets, or live operations appear in any request. Model selection follows the ordered fallback of cios-model first, then gemini, groq, openrouter, and local execution last. Each report begins with a level-two heading, uses only plain ASCII punctuation, and remains between one hundred twenty and three hundred words. Content lists missing sections, states the exact kernel files involved, and describes the minimal additions needed. Reports avoid code fences and focus on factual statements that support later unified-diff patches. Submissions respect additive file rules and load-guard limits while targeting only freestanding C11 sources in the kernel directory.
