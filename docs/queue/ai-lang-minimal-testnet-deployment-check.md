# Ai Lang Minimal Testnet Deployment Check

<!-- drafted by the CIOS dev queue (job #14085, model tier large); merged on green CI, reported -->
## AI lang: Minimal testnet deployment checklist doc

This document outlines the required steps for any AI lang deployment targeting testnet environments only. All activity remains confined to paper or simulated testnet runs. No mainnet access, real wallets, keys, secrets, or live trading commands are permitted at any stage.

The model selection follows a strict fallback chain: cios-model first, then gemini, groq, openrouter, and finally local execution. Each step must confirm the prior model is unavailable before proceeding.

Acceptance requires real logic present inside the target file. Stubs, comment-only sections, or scaffolding changes are rejected. Tests must fail in the absence of the intended modification and pass once applied. Both the host gate and full CI pipeline must report green status.

Evidence consists of captured test output plus the exact unified diff that produced the passing result. The diff must apply cleanly via git apply without three-way merges or missing context. Documents stay between 120 and 300 words, begin with a level-two heading, and use only plain ASCII punctuation. No code fences appear in the final file.
