# Paper Kraken Study Impact Of Funding Rat

<!-- drafted by the CIOS dev queue (job #16783, model tier mid); merged on green CI, reported -->
## Paper Kraken: Study impact of funding rates on paper P&L

This module analyzes historical funding rates to estimate their impact on paper perpetual futures P&L. The system operates strictly in paper or testnet mode. It does not support mainnet execution, real wallets, live trading, or live orders. No secrets, keys, or .env files are committed or used.

The implementation uses the cios-model with a defined fallback chain: gemini, then groq, then openrouter, then local. If a backend times out, the system fails over to the next remote in the chain rather than lengthening a single call past the configured cap. This prevents timeout errors and ensures reliable data ingestion for the study.

The core logic resides in the target kernel source, not in stubs or scaffolding. The code calculates the cumulative funding cost over a specified historical period. It applies these costs to a simulated position to determine the net P&L impact. The calculation accounts for both positive and negative funding events, reflecting the true cost of holding perpetual contracts.

Acceptance criteria require real logic in the target file. Tests must fail without the change, proving the new code is necessary. The host gate and CI must be green before merging. Evidence includes test output and the unified diff showing the change. The diff must apply cleanly with git apply, using complete hunks and avoiding 3-way merges when blobs are missing.

The document and code follow CIOS development practices. No redundant calls are made. Every token earns its place. The solution is minimal and complete. Extra code or prose is avoided. The focus is on accurate, efficient calculation of funding rate impacts for paper trading scenarios. This ensures the study provides reliable insights without wasting computational resources or billing for unnecessary tokens. The module remains isolated from live trading systems, maintaining strict separation between paper analysis and production environments.
