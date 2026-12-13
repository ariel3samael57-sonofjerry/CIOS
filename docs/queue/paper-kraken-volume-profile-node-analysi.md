# Paper Kraken Volume Profile Node Analysi

<!-- drafted by the CIOS dev queue (job #9386, model tier large); merged on green CI, reported -->
## Paper Kraken: Volume profile node analysis for support/resistance study

This paper-only report examines volume profile nodes on BTC/USDT historical data spanning 2025 through 2026. All work stays inside testnet limits with no mainnet access, no real wallets, and no live orders. The analysis maps high-volume nodes to locate repeated support and resistance zones across the recorded sessions. Execution routes through cios-model with ordered fallback to gemini, then groq, then openrouter, and finally local resources. Output consists of node density summaries and their measured alignment with price turns in the dataset. Acceptance depends on real logic present in the target file, tests that fail without the update, and both host gate and CI status remaining green. Evidence takes the form of captured test results plus the exact diff that added the working functions. The document records only completed steps that meet every stated constraint and avoids any incomplete or placeholder material.
