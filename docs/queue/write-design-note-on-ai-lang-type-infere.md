# Write Design Note On Ai Lang Type Infere

<!-- drafted by the CIOS dev queue (job #11656, model tier large); merged on green CI, reported -->
## AI Lang Type Inference Limits

This design note outlines limits for type inference in the AI lang compiler roadmap. The work targets kernel sources under paper and testnet conditions only. No mainnet activity, real wallets, keys, or live services are involved at any stage.

Type inference in AI lang must remain sound for freestanding C11 subsets used in kernel components such as cc.c and evolve.c. Current limits appear when polymorphic calls cross module boundaries or when fixed-point arithmetic interacts with generic containers. Inference fails to resolve without explicit annotations in those cases, leading to downstream compilation errors that surface only under full test runs.

The plan calls for cios-model with the fallback chain gemini, then groq, then openrouter, then local. Each step supplies evidence through failing tests that pass only after the inference logic change. Host gate checks and CI must stay green. Real logic replaces any prior scaffolding. The resulting document records measured limits, required annotations, and test vectors that demonstrate the boundary conditions.
