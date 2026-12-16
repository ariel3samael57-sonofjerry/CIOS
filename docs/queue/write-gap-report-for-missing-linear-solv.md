# Write Gap Report For Missing Linear Solv

<!-- drafted by the CIOS dev queue (job #14683, model tier large); merged on green CI, reported -->
## Gap Report: Missing Linear Solver in SEAL for STEM Kit

The CIOS kernel tree at version 0.99.0 contains no linear solver implementation inside any SEAL component or STEM kit engineering path. Kernel sources list files such as evolve.c, paper_fitness.c, and fitness_drawdown.c that perform fixed-point calculations and regime penalties, yet none supply matrix factorization, least-squares routines, or iterative solvers required for STEM feedback loops. Acceptance criteria demand real logic rather than stubs, plus tests that fail without the addition and pass after host gate plus CI green. Evidence must include test output and an applying diff. All activity remains restricted to paper or testnet runs with cios-model fallback through gemini, groq, openrouter, and local. No mainnet, wallets, or keys are referenced. The absence creates a measurable gap between current fitness and regime modules and the needed solver for complete STEM kit operation. A minimal addition would close this gap while respecting load guards and additive drive rules.
