# Document Ai Lang 1 1 Closed Loop Interfa

<!-- drafted by the CIOS dev queue (job #10216, model tier large); merged on green CI, reported -->
## Document AI lang 1.1 closed-loop interface contract

This research document outlines the closed-loop interface contract for AI lang version 1.1 in the CIOS kernel. The contract defines interaction points between the kernel scheduler and external model calls under paper or testnet conditions only. Model selection follows a fixed fallback chain that begins with cios-model and proceeds through gemini, groq, openrouter, and local execution when prior options are unavailable. All calls remain confined to simulated environments with no live network exposure.

The contract requires that any target implementation contain executable logic rather than placeholder comments or scaffolding. Verification depends on tests that produce failures in the absence of the intended change, followed by successful execution after the modification. Evidence consists of captured test output together with the corresponding unified diff. Host gate checks and full CI runs must both complete without errors before acceptance. The interface records sequence numbers for each closed-loop cycle and enforces strict separation between training data paths and inference paths. All measurements stay within the documented fitness and risk modules already present in the kernel sources.
