# Document Interface For Simulation Timest

<!-- drafted by the CIOS dev queue (job #3145, model tier large); merged on green CI, reported -->
## Document interface for simulation timestep hook in SEAL

The simulation timestep hook in SEAL provides a stable entry point for engineering simulation applications running under CIOS version 0.99.0. It accepts a single integer timestep value and returns a status code that indicates whether the step completed without error. Callers must supply only paper or testnet data sets. No mainnet connections, real wallets, or live orders are permitted at any stage.

The hook integrates with the kernel scheduler through the existing claim and observe mechanisms. It records each step outcome in the journal for later review. Applications register the hook once during initialization and then invoke it on every discrete time advance. Error paths return negative codes that the caller must handle before the next step.

All operations remain within the freestanding C11 environment of the kernel sources. SEAL code that uses the hook must stay additive and must not alter existing drive files. Validation occurs through the doc target check before any merge. The interface supports only offline or simulated workloads to keep resource use within t3.micro limits.

<!-- drafted by the CIOS dev queue (job #14821, model tier large); merged on green CI, reported -->
## Document interface for simulation timestep hook in AI lang

This paper-only engineering research note outlines the interface for a simulation timestep hook intended for AI lang contracts in the CIOS kernel. The hook provides a controlled entry point during each discrete simulation step, allowing regime detection, fitness evaluation, and position sizing logic to execute without external dependencies. It operates strictly within testnet or paper environments and rejects any path that could reach live execution.

The interface accepts a fixed set of inputs: current equity series, return vector, and regime flags. It returns an updated state vector and a scalar fitness value computed in milli-units. All arithmetic uses the existing fixed-point routines already present in evolve.c and paper_fitness.c. No new cryptographic material or network calls are introduced.

Implementation requires real logic inside the target file rather than comment placeholders. Tests must demonstrate failure before the change and passage afterward, with host gate verification and green CI output recorded as evidence. The design follows additive-only updates to Drive files and prefers changes expressed through Skynet or SEAL constructs when feasible. Fallback model selection uses the defined chain of gemini, groq, openrouter, then local execution. Total length of the resulting document section remains between 120 and 300 words with plain ASCII punctuation only.
