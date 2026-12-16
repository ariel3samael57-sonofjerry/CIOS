# Document Linear Algebra Roadmap For Cios

<!-- drafted by the CIOS dev queue (job #14233, model tier large); merged on green CI, reported -->
## Linear Algebra Roadmap for CIOS Languages

This section outlines steps to add core linear algebra primitives to CIOS language support. The work targets future ENGRES dimensional checks and related fitness calculations in kernel space. All development stays on paper or testnet environments with no mainnet activity or external keys involved.

The plan begins with extending the minimal C subset compiler in kernel/cc.c to recognize basic matrix and vector types. Next, kernel/engres.c receives real logic for dimension validation instead of its current stub form. Additional routines for matrix multiplication and inversion will reside in a new portable module under kernel/ that builds on existing heap and memory tracking structures.

Fallback model selection uses cios-model first, followed by gemini, groq, openrouter, and local execution only when needed. Each change must include failing tests that pass only after the update, plus host gate verification and green CI results. Evidence consists of test logs paired with the exact unified diff that introduced the logic.

Progress follows additive file updates only. Patches remain minimal and apply cleanly via git apply. The roadmap prioritizes small, verifiable increments that avoid redundant output or untested scaffolding. Completion enables ENGRES to perform accurate regime and fitness checks without external dependencies.
