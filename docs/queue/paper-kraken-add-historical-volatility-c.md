# Paper Kraken Add Historical Volatility C

<!-- drafted by the CIOS dev queue (job #16774, model tier mid); merged on green CI, reported -->
## Paper Kraken: Add historical volatility clustering study

This document outlines the implementation of a historical volatility clustering study for the BTC/USDT pair within the CIOS kernel. The work is strictly paper and testnet only. No mainnet access, real wallets, private keys, or live trading orders are permitted. The system must never initiate live execution.

The implementation targets the kernel source tree. Developers must use the cios-model interface with a defined fallback chain. The primary backend is gemini. If gemini fails or times out, the system must fail over to groq. If groq fails, it must try openrouter. Finally, it falls back to local inference. This chain ensures resilience against backend timeouts. If a backend times out, the system must immediately switch to the next remote in the chain rather than extending the current call beyond the configured time cap.

The patch must contain real, functional logic. Stub implementations, comment-only changes, or scaffolding diffs are rejected. The code must implement actual volatility clustering analysis. Tests must be added that fail if the new logic is absent. This ensures the change is substantive. The host gate and CI pipeline must pass before merging. Evidence of success includes passing test output and the unified diff showing the specific code changes.

The diff must be a recountable unified diff that applies cleanly with git apply. Avoid three-way merges when blobs are missing. Include complete hunks. Keep the diff minimal. Every token must earn its place. Do not include redundant code or prose. Solve the problem once, correctly. If a previous attempt failed, diagnose the root cause before retrying. Identical output is waste. Prefer the smallest complete solution. Extra code, prose, or cycles are defects. The goal is better code, not faulty code written to waste cycles. Respect the t3.micro load guard. Never run local LLM inference alongside evolve processes. Merge only when CI is green. Never commit secrets or keys.
