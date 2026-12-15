# Paper Kraken Study Weekend Gap Statistic

<!-- drafted by the CIOS dev queue (job #11695, model tier large); merged on green CI, reported -->
## Paper Kraken: Study weekend gap statistics across major pairs

This paper-only research slice examines weekend gap statistics for major pairs inside the CIOS kernel. All work stays on simulated or testnet data with no mainnet access, live orders, wallets, or keys. The analysis runs through the cios-model chain that begins with gemini, then falls back to groq, openrouter, and local execution. Gap measurements capture price differences between Friday close and Monday open across selected instruments. Outputs update fitness and risk modules for strategy evaluation. Real logic resides in the target files, supported by tests that fail without the update. Integration occurs only after host gate review and full CI passage, with evidence limited to test logs and the applied diff. The approach follows additive documentation rules and avoids any scaffolding or comment-only changes.
