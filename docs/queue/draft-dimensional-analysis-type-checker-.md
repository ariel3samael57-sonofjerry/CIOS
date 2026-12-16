# Draft Dimensional Analysis Type Checker 

<!-- drafted by the CIOS dev queue (job #12080, model tier large); merged on green CI, reported -->
## Draft dimensional-analysis type checker spec for Skynet numerics

This section defines a paper-only type checker for dimensional analysis in Skynet numerics. The checker operates on fixed-point and double values used in evolve.c, fitness.c, paper_fitness.c, and related modules such as kraken_fitness.c and fitness_calmar.c. It enforces unit consistency for quantities including returns, drawdown, volatility, and equity curves without any mainnet, wallet, or live-order references.

The implementation adds real logic inside kernel/ to validate dimension tags at compile time for freestanding C11 sources. Tests in test_vectors and walkforward modules must fail when the checker is absent, confirming the change supplies executable checks rather than comments. CI runs on the host gate with green status after the addition, and evidence consists of the failing test output before the edit plus the resulting unified diff.

Fallback model chain for generation remains gemini then groq then openrouter then local. All work stays within testnet or paper constraints. The checker integrates with existing callgraph and static_analysis paths to avoid extra runtime cost on t3.micro hardware.

<!-- drafted by the CIOS dev queue (job #14175, model tier large); merged on green CI, reported -->
## Draft dimensional analysis type checker spec for SEAL

This section defines a language feature for engineering units support inside the SEAL subsystem of CIOS 0.99.0. The checker enforces dimensional consistency on numeric expressions during compilation and runtime verification passes. It operates only on paper or testnet workloads and rejects any path that could reach live execution.

The design uses cios-model with the ordered fallback gemini then groq then openrouter then local. Real logic must reside in the target files. Stubs, comment-only changes, or scaffolding are unacceptable. Tests must fail before the edit and pass after it. Host gate checks plus full CI must remain green. Evidence consists of captured test output together with the exact unified diff that produced the result.

Implementation adds a compact unit table and a single recursive descent validator. The validator walks expression trees once, records base dimensions, and reports mismatches with line numbers. No external libraries or persistent state are introduced. Changes stay inside kernel/ and the SEAL front-end only. All numeric paths default to dimensionless unless an explicit unit annotation is supplied.
