# Study Of Overnight Gap Effects On Paper 

<!-- drafted by the CIOS dev queue (job #17457, model tier mid); merged on green CI, reported -->
## [requeue #8740] Study of overnight gap effects on paper BTC positions

This document outlines the requeued analysis for overnight gap effects on paper Bitcoin positions. The original branch for this task is missing from both local and remote repositories, indicating the work was never merged. The current objective is to implement real logic in the target kernel module, specifically within the existing paper trading infrastructure. The implementation must avoid stubs, comment-only changes, or scaffolding diffs. All code must be freestanding C11 compatible with the CIOS kernel environment.

The analysis focuses on historical volatility during overnight sessions. It calculates gap sizes relative to the previous close and measures their impact on paper portfolio equity. The logic must integrate with the existing walk-forward testing framework to ensure robustness. No mainnet connections, real wallets, or live trading are permitted. The system operates strictly in paper or testnet mode. Security guards remain untouched.

Acceptance criteria require tests that fail without the new logic. The host gate and CI pipeline must pass. Evidence includes test output and the unified diff showing the changes. The model chain for this task follows the fallback order: gemini, then groq, then openrouter, then local. If a backend times out, the system fails over to the next remote in the chain rather than extending the single call duration.

The patch must apply cleanly using git apply. Unified diffs must be recountable and avoid three-way merges when blobs are missing. The code should be minimal, solving the problem once correctly without redundant calls or extra prose. Every token must earn its place. The final output must be a complete, functional module that passes all static analysis and dynamic tests. This ensures the study provides actionable insights into overnight risk management for paper positions without introducing unnecessary complexity or waste.
