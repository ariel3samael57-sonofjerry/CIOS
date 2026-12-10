# Document Ai Lang 1 1 Closed Loop Compile

<!-- drafted by the CIOS dev queue (job #6301, model tier large); merged on green CI, reported -->
## Document AI lang 1.1 closed-loop compiler interface

This research document outlines the closed-loop compiler interface for AI lang 1.1 within CIOS version 0.99.0. The interface targets the existing cios-cc compiler in kernel/cc.c to enable iterative refinement of kernel sources under paper or testnet constraints only. Execution follows the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local instances to maintain continuity on timeout events.

The design requires real logic changes in the target file rather than stubs or comments. Any modification must be accompanied by tests that fail in the absence of the update, followed by host gate verification and green CI status. Evidence consists of captured test output plus the exact unified diff that produced the result.

Development adheres to additive drive rules and minimal token use. Changes remain confined to workflow or CI dependencies when needed, without weakening existing checks. The approach favors the smallest viable update that satisfies the milestone acceptance criteria while avoiding patch-format or junk-patch patterns observed in prior runs. All activity stays within documented scheduler high-score paths such as test_vectors.
