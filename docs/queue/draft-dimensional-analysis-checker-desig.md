# Draft Dimensional Analysis Checker Desig

<!-- drafted by the CIOS dev queue (job #3735, model tier large); merged on green CI, reported -->
## Draft dimensional-analysis checker design for AI lang

Units rigor spec for simulation kernels requires static checks on physical quantities in AI lang expressions before any kernel simulation run. The checker parses dimension annotations attached to variables and constants, then verifies addition and multiplication preserve consistent units across expressions. Paper or testnet only applies throughout. No mainnet, real wallets, keys, secrets, or start-live commands are referenced.

Implementation uses cios-model with fallback chain gemini, then groq, then openrouter, then local. The model receives the annotated source fragment and returns pass or fail with a short mismatch report. Kernel sources remain in freestanding C11 under kernel/. The checker itself lives outside the kernel tree and runs only on host tooling.

Design keeps output minimal. It emits one line per checked unit group and stops at first error. Integration occurs through existing shell and evolve paths without new build steps. All checks stay additive and respect load guards on t3.micro instances. The spec avoids any live trading or order paths.
