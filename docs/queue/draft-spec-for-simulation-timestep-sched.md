# Draft Spec For Simulation Timestep Sched

<!-- drafted by the CIOS dev queue (job #6028, model tier large); merged on green CI, reported -->
## Draft spec for simulation timestep scheduler in SEAL

This document outlines a paper-only design for a simulation timestep scheduler inside the SEAL subsystem of CIOS version 0.99.0. The scheduler advances discrete time steps for kernel-level models while remaining confined to testnet or simulated environments. It integrates with existing structures in kernel/evolve.c and kernel/sched.c to manage fixed-point fitness updates and turnover calculations without introducing live execution paths.

The core loop selects the next timestep based on queued events from observe.c and journal.c. Each step applies deterministic updates to strategy weights drawn from paper_fitness and paper_risk modules. Fallback model selection follows the chain cios-model then gemini then groq then openrouter then local, with each remote invoked only after the prior one returns a timeout or error. No persistent state crosses into real hardware or external networks.

Acceptance requires that the implementation contain executable logic rather than placeholders. Tests must demonstrate failure before the change and success afterward, with host gate verification and green CI results. Evidence consists of captured test output paired with the exact unified diff that produced the passing run. All work stays additive and respects the t3.micro load guard. The design avoids any mainnet references or credential handling.

<!-- drafted by the CIOS dev queue (job #12898, model tier large); merged on green CI, reported -->
## Draft Spec for Simulation Timestep Scheduler in AI Lang

This section defines a numeric stepping scheduler for simulation timesteps in engineering applications. The scheduler advances discrete time steps using fixed or adaptive increments while tracking state changes for models in AI lang. All operations remain restricted to paper or testnet environments with no mainnet access, real wallets, keys, secrets, or live starts permitted.

Implementation relies on cios-model with an explicit fallback chain of gemini followed by groq, then openrouter, and finally local execution. The core logic must reside in the target file as executable code rather than stubs or comments. Tests are required to fail in the absence of the change, and both host gate checks and CI must pass with green status. Evidence consists of captured test output together with the precise diff that introduces the scheduler.

The design supports only additive updates to existing kernel structures. Numeric stepping integrates directly with existing fitness and regime modules to enable repeatable engineering simulations. Word count and format constraints ensure the document stays concise and machine readable.

<!-- drafted by the CIOS dev queue (job #4460, model tier mid); merged on green CI, reported -->
## Draft spec for simulation timestep scheduler in Skynet (ENGRES)

The simulation timestep scheduler coordinates discrete-time advances for paper-only or testnet-only experiments. Each tick represents a deterministic quantum of simulated time; the scheduler must guarantee monotonic progression, reproducible ordering, and bounded latency.  

1. **Tick Generation** - The scheduler emits a tick event at a configurable interval (default 1ms simulated). Real-time wall-clock is decoupled; the scheduler advances only when all registered subsystems report completion of the prior tick.  

2. **Subsystem Coordination** - Subsystems (e.g., market data, risk models, ENGRES fitness evaluation) register a callback and a maximum processing budget per tick (e.g., 200s). The scheduler enforces the budget; overruns are logged and the subsystem is throttled on the next tick.  

3. **Model Inference Fallback** - When a subsystem requires a language model, the scheduler invokes the CIOS model chain: first Gemini, then Groq, then OpenRouter, finally a local fallback. If a remote call exceeds its timeout, the scheduler aborts the request and immediately falls back to the next provider, never extending a single call beyond its cap.  

4. **Error Ledger Integration** - The scheduler consults the Mistakes ledger. Repeated "junk-patch" entries trigger a mandatory review pause; any "timeout" entry forces the next tick to use the next-available model provider without delay.  

5. **Determinism & Replay** - All tick inputs and outcomes are recorded in the journal subsystem. Replay mode re-executes ticks from the log, ignoring live model calls and using deterministic stub responses.  

The design adheres to CIOS development practices: minimal state changes, no secret handling, and strict fallback handling to avoid wasteful retries.
