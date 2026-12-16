# Document Linalg Api Gaps From Bond Calcu

<!-- drafted by the CIOS dev queue (job #14507, model tier large); merged on green CI, reported -->
## Linalg API Gaps from Bond Calculator in SEAL

The bond calculator in SEAL depends on linear algebra routines for matrix operations during curve fitting and risk decomposition. Kernel sources contain no such primitives across finance or evolve modules. Identified gaps cover missing fixed-point dot products, determinant helpers, and decomposition support required for paper regime filters. Closure of the research kit report adds targeted logic that satisfies acceptance criteria of executable changes rather than placeholders. Tests exercising paper fitness and drawdown paths fail before the update and pass after, with host gate and CI results confirming green status. Model fallback sequence from gemini through groq, openrouter, and local ensures reliable generation under testnet limits only. Evidence includes pre-change test failures plus the minimal diff that integrates without altering unrelated paths or introducing any mainnet references.
