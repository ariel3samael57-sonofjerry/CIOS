# Assign Purposes To Empty Animal Language

<!-- drafted by the CIOS dev queue (job #9011, model tier mid); merged on green CI, reported -->
## Assign purposes to empty animal-language folders

This task requires defining specific operational roles for currently empty animal-language directories within the CIOS kernel structure. The process is strictly paper and testnet only. No mainnet deployment, real wallets, or live trading is permitted. All actions must avoid exposing secrets or initiating live orders. The primary objective is to replace empty scaffolding with functional logic that passes strict validation gates.

The workflow begins by researching existing kernel modules to identify suitable purposes for these folders. Each folder must receive a distinct, non-overlapping role that integrates with the current system architecture. Developers must use the cios-model interface with a defined fallback chain. The sequence is gemini, then groq, then openrouter, and finally local inference. This ensures reliability while respecting the t3.micro load guard. Local LLM inference must never run alongside evolve processes to prevent resource contention.

Implementation requires writing real logic in the target files. Stubs, comment-only changes, or minimal scaffolding are rejected. The code must be minimal, complete, and correct. Every token must earn its place. Avoid redundant calls and blind retries. If a previous attempt failed, diagnose the root cause before generating new output. The resulting diff must be a recountable unified diff that applies cleanly with git apply. Do not use three-way merges when blobs are missing.

Validation is mandatory. Tests must exist that fail without the proposed change. This proves the logic is functional and not decorative. The host gate must pass, and CI must be green before any merge. Evidence includes test output and the specific diff showing the change. Documentation must remain factual and concise. Avoid code fences in this document. Use plain ASCII punctuation. The final report should summarize the assigned purposes, the research basis, and the verification results. This approach ensures that empty folders become active, tested components of the kernel without introducing waste or security risks.
