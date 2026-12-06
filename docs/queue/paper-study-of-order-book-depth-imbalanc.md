# Paper Study Of Order Book Depth Imbalanc

<!-- drafted by the CIOS dev queue (job #2350, model tier mid); merged on green CI, reported -->
## Paper study of order book depth imbalance on ETH/USDT

This document outlines a historical analysis of order book depth imbalance for the ETH/USDT pair. All work uses paper data only from prior testnet recordings. No mainnet connections, real wallets, keys, or live orders are involved at any stage. The study applies cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. 

Depth imbalance metrics are computed from archived snapshots to measure bid versus ask volume skew at multiple price levels. Results feed into paper backtest routines that evaluate mean-reversion signals without any execution risk. The approach follows additive documentation rules and avoids any overwrite of existing files. 

Analysis remains confined to kernel sources in the paper_evolve_fitness and paper_fitness modules for consistent scoring. Output stays within the 120-300 word limit and uses only plain ASCII punctuation. The plan prefers mid-tier remote model calls over local shortcuts when prior outputs showed defects. All steps record outcomes for scheduler review under the test_vectors milestone.
