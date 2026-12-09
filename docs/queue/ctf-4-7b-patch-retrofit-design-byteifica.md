# Ctf 4 7B Patch Retrofit Design Byteifica

<!-- drafted by the CIOS dev queue (job #7005, model tier large); merged on green CI, reported -->
## CTF-4: 7B patch-retrofit design (byteification; v1.1-gated)

This document outlines a staged byteification retrofit for Qwen2.5-Coder-7B under CIOS-7B v1.1 gates. Execution requires Phase 1 win criteria and Adam GPU budget approval. The plan retains the 28-layer global stack with a local encoder/decoder interface at dimension 3584. A boundary predictor uses 1-byte lookahead prefill to produce fused 512-symbol byte-plus-boundary output. Freed embedding capacity yields approximately 545 million parameters.

Stage 1 performs behavior matching with Qwen tokenizer boundaries as supervision while the global stack remains frozen. A 1-2 billion token-equivalent proof is required. T4-prototype feasibility uses 8-bit frozen weights. Stage 2 runs full training with global learning rate at one-tenth the local rate on a general code-plus-text mix upweighted for CIOS content. Boundary merging improves from 4.4 to 6 bytes per patch. Token budgets are 5 billion at roughly 147 H100-hours costing 325-485 USD, 10 billion at 650-975 USD, and 49 billion at 3.2-4.8 thousand USD. The full 7B training state occupies 112 GB and cannot reside on a 16 GB T4.

Task-arithmetic ports the CIOS-7B v1.1 deltas. Eval gates require retention within 1-2 points on MMLU, HumanEval, and MBPP pass@1 and pass@16, plus full CIOS-7B bar, character and series ingestion gains, and throughput measured in jobs per hour at equal quality. Phase 3 scales from scratch under Chinchilla-minimum 7B cost of 11-17 thousand USD on H100, with competitive 1-2 trillion token-equivalent runs at 81-243 thousand USD plus overhead and a 1B intermediate at 232-348 thousand USD. All work is design only on rented GPUs.
