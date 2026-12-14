# Write Design Doc For Ai Lang Type Infere

<!-- drafted by the CIOS dev queue (job #10304, model tier large); merged on green CI, reported -->
## Design for AI Lang Type Inference on Contracts

This document outlines preparation of type inference logic for AI lang contracts under testnet conditions only. The approach centers on cios-model invocation with an explicit fallback sequence of gemini, groq, openrouter, and local execution to maintain reliability without external dependencies. Real inference routines will be placed directly in the target kernel module, ensuring executable checks for contract signatures and variable bindings rather than placeholders. 

Test cases will be added that exercise the new paths and fail on the prior state, confirming coverage before any merge. Host gate verification plus full CI execution will be required for acceptance, with captured output and the precise diff serving as evidence. All work remains confined to paper or testnet artifacts, excluding any live network actions or credential material. The resulting module will integrate into the existing evolve and claim flows while preserving freestanding C11 constraints and avoiding unnecessary file modifications.
