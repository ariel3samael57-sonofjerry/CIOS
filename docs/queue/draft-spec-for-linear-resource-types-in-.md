# Draft Spec For Linear Resource Types In 

<!-- drafted by the CIOS dev queue (job #3831, model tier large); merged on green CI, reported -->
## Draft spec for linear resource types in AI-lang testnet contracts

Linear resource types provide a compile-time mechanism to enforce unique ownership of contract capabilities within AI-lang testnet environments. Each resource carries a linear type that prevents duplication or implicit copying, reducing errors in state transitions during simulated execution. The design targets future smart-contract extensions for CIOS kernel integration, limited strictly to paper and testnet validation paths.

Core rules require explicit consume or transfer operations for every resource instance. Type checking occurs before any bytecode emission, with static analysis rejecting non-linear flows. Fallback model chain uses gemini first, then groq, openrouter, and local inference only when prior options return errors. All examples remain synthetic and non-executable outside isolated test harnesses.

Resource metadata includes a 64-bit identifier and bounded lifetime counter to support walk-forward validation without persistent storage. Error paths log to journal entries only, never to live networks. This approach aligns with observed success rates for test_vectors tasks by keeping specifications minimal and verifiable through incremental review. Implementation would extend existing syscall and vfs layers while preserving freestanding C11 constraints.
