# Draft Linear Algebra Api Spec For Future

<!-- drafted by the CIOS dev queue (job #5654, model tier large); merged on green CI, reported -->
## Draft linear algebra API spec for future matrix solvers in CIOS langs

This section outlines a minimal linear algebra interface to support matrix operations in future CIOS language extensions. It closes identified gaps in prior convolution handling and norm calculations by building on existing kernel components such as fixed_sqrt.c, fp_sqrt.c, fitness.c, paper_fitness.c, and evolve.c. The design remains restricted to paper or testnet contexts with no external network actions or credential use.

Core functions include matrix multiply, vector dot product, and norm computation using fixed-point arithmetic to match freestanding C11 constraints in kernel sources. Integration points target evolve fitness loops and monte_carlo stubs for regime evaluation. Fallback model chain for generation uses cios-model first, followed by gemini, groq, openrouter, and local execution only when needed. All additions stay additive, respect t3.micro limits, and require green CI before merge. The spec prioritizes small, verifiable hunks that apply cleanly without three-way merges.
