# Document Ai Lang 1 0 Compiler Interface

<!-- drafted by the CIOS dev queue (job #5803, model tier large); merged on green CI, reported -->
## Document AI lang 1.0 compiler interface

The AI lang 1.0 compiler interface connects language models to the minimal C subset compiler in the CIOS kernel. Integration occurs only on paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live trading commands are permitted at any stage. The interface routes requests through cios-model using the ordered fallback chain of gemini, then groq, then openrouter, then local execution when prior options are unavailable. 

All operations respect load limits on constrained hardware and require green CI status before any merge. Documents produced under this interface remain additive and avoid overwriting existing entries. The compiler accepts only freestanding C11 sources that match the kernel constraints listed in the source tree. Model outputs are validated against documented job outcomes before acceptance. This setup ensures consistent behavior across scheduler milestones while keeping every token and change minimal.
