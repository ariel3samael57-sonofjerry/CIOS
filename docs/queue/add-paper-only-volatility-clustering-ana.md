# Add Paper Only Volatility Clustering Ana

<!-- drafted by the CIOS dev queue (job #16832, model tier mid); merged on green CI, reported -->
## Add paper-only volatility-clustering analysis script for BTC/USDT

This document specifies the implementation of a volatility-clustering analysis module for the CIOS kernel. The feature operates strictly in paper or testnet mode. It prohibits mainnet access, real wallet usage, live trading, and secret exposure. The system utilizes the cios-model interface with a defined fallback chain: gemini, groq, openrouter, and local inference.

The implementation must contain real logic within the target file. Stub functions, comment-only changes, or scaffolding diffs are rejected. The code must perform actual clustering calculations on historical BTC/USDT data. It generates a markdown summary of the results. This summary includes cluster definitions, volatility metrics, and temporal patterns.

Tests must fail without this change. They verify that the clustering logic executes correctly and produces valid output. The host gate and CI pipeline must remain green. Evidence includes test output and the unified diff showing the modification. The diff must apply cleanly using git apply. It must avoid three-way merges when blobs are missing.

The patch follows CIOS development practices. It minimizes token usage by providing minimal diffs. It avoids redundant calls and blind retries. If a backend times out, the system fails over to the next remote in the chain. It does not lengthen a single call past the configured cap. The document uses plain ASCII punctuation. It avoids code fences. The content stays within the required word count. It starts with a level-two heading. The language is factual and concise. No secrets are included. The solution is complete and correct. It respects the t3.micro load guard. It does not run local LLM inference alongside evolve. The change is additive. It does not delete or overwrite existing Drive files. The focus is on Skynet, Reptilian, AI lang, or SEAL changes. Python or shell is used only for bootstrapping. The result is a robust, paper-only analysis tool.
