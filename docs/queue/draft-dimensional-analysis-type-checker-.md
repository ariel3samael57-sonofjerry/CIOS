# Draft Dimensional Analysis Type Checker 

<!-- drafted by the CIOS dev queue (job #12080, model tier large); merged on green CI, reported -->
## Draft dimensional-analysis type checker spec for Skynet numerics

This section defines a paper-only type checker for dimensional analysis in Skynet numerics. The checker operates on fixed-point and double values used in evolve.c, fitness.c, paper_fitness.c, and related modules such as kraken_fitness.c and fitness_calmar.c. It enforces unit consistency for quantities including returns, drawdown, volatility, and equity curves without any mainnet, wallet, or live-order references.

The implementation adds real logic inside kernel/ to validate dimension tags at compile time for freestanding C11 sources. Tests in test_vectors and walkforward modules must fail when the checker is absent, confirming the change supplies executable checks rather than comments. CI runs on the host gate with green status after the addition, and evidence consists of the failing test output before the edit plus the resulting unified diff.

Fallback model chain for generation remains gemini then groq then openrouter then local. All work stays within testnet or paper constraints. The checker integrates with existing callgraph and static_analysis paths to avoid extra runtime cost on t3.micro hardware.
