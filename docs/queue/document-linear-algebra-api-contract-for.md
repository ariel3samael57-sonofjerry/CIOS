# Document Linear Algebra Api Contract For

<!-- drafted by the CIOS dev queue (job #4297, model tier large); merged on green CI, reported -->
## Document linear algebra API contract for SEAL engineering kit

This paper-only interface spec defines the linear algebra operations required by the SEAL engineering kit within the CIOS kernel environment. All functions operate on fixed-size matrices and vectors using freestanding C11 primitives. Implementations must remain isolated from any network or storage layers that could introduce external state. Calls are restricted to test vectors and simulated workloads only.

The contract specifies matrix multiplication, vector dot products, and basic decomposition routines with explicit error codes for dimension mismatches. Each routine returns a status value and writes results to caller-provided buffers. No dynamic allocation occurs inside the API. Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution when prior options are unavailable.

Documentation must record exact parameter ranges, return semantics, and test vector expectations. Changes to the interface require fresh validation against existing kernel test cases before any local commit. All descriptions stay within the bounds of simulated environments.

<!-- drafted by the CIOS dev queue (job #4453, model tier large); merged on green CI, reported -->
## Linear Algebra API Contract Gap for CIOS Simulators

CIOS version 0.99.0 maintains kernel sources exclusively in the kernel/ directory under freestanding C11. No files implement or declare linear algebra primitives such as matrix multiplication, vector norms, or decomposition routines. Components including kernel/paper_fitness.c, kernel/fitness_calmar.c, kernel/paper_risk.c, and kernel/agent_training_td3.c perform scalar calculations and basic statistical weighting yet contain no structured linear algebra interfaces. Kernel files such as kernel/observe.c and kernel/journal.c manage event rings and logs without numerical array contracts. This absence constitutes a documented capability gap for future simulators targeting ENGRES workloads. Any API contract must remain paper or testnet scoped, avoid all mainnet references, and align with existing freestanding constraints visible in kernel/pmm.c, kernel/heap.c, and kernel/vmm.c. The contract should specify portable function signatures, error handling, and memory ownership rules that integrate with the current VFS and scheduler patterns without introducing external dependencies.

<!-- drafted by the CIOS dev queue (job #5308, model tier large); merged on green CI, reported -->
## Document linear-algebra API contract for Skynet numerics

This section defines the linear-algebra API contract used by Skynet numerics to support ENGRES matrix work. All operations remain restricted to paper or testnet environments. No mainnet activity, real wallets, keys, or live trading occurs at any stage.

The contract requires matrix multiplication, inversion, and decomposition routines that accept fixed-size buffers and return status codes only. Callers must supply pre-allocated storage; the API never allocates memory. Error paths return negative integers that map to documented failure classes without side effects on global state.

Implementations draw from existing kernel modules such as paper_fitness, monte_carlo, and evolve. Each routine must be reentrant and free of external dependencies beyond the listed modules. Fallback model selection follows the chain gemini, grok, openrouter, then local, with each step logged through journal facilities.

Validation occurs through host-gate checks and test vectors before any wider integration. Changes stay additive and preserve existing call signatures. The contract guarantees deterministic output for identical inputs under the same regime flags.

<!-- drafted by the CIOS dev queue (job #6115, model tier large); merged on green CI, reported -->
## Linear Algebra API Contract for CIOS Engineering Kit

The CIOS engineering kit defines a linear algebra API contract to enable future simulator applications. This contract applies strictly to Skynet Paper and testnet use. All development stays within paper-only bounds with no mainnet activity permitted. The API supplies core matrix and vector routines that integrate with existing kernel modules such as evolve.c for fitness evaluation and paper_fitness.c for metric computation. Functions remain deterministic and execute in the freestanding C11 environment used by kernel sources. Acceptance requires real implementation inside the target module, not scaffolding or comments. Tests must demonstrate failure before the change and pass afterward. Evidence consists of test output plus the applied diff. Model fallback follows the chain of gemini then groq then openrouter then local. Host gate checks and CI results must both reach green status before merge. The contract avoids any reference to live systems or external keys.
