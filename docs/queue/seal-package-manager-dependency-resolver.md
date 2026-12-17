# Seal Package Manager Dependency Resolver

<!-- drafted by the CIOS dev queue (job #4165, model tier large); merged on green CI, reported -->
## SEAL package manager dependency resolver design note

The SEAL package manager dependency resolver provides a minimal mechanism to track and satisfy package relations within the CIOS kernel environment. It operates exclusively on paper or testnet data sets and avoids any live network actions or external asset references. The resolver builds a directed graph of declared dependencies and performs a single topological pass to order installation steps. This ordering supports later stdlib integration by ensuring core modules load before optional extensions.

Resolution decisions route through cios-model with an explicit fallback sequence of gemini, groq, openrouter, and local execution. Each step records only the final accepted order and discards intermediate model outputs to limit storage. The design limits output size to the smallest complete list of package identifiers and version constraints. No additional metadata or logs are emitted beyond the required order.

The resolver integrates with existing VFS and journal primitives already present in the kernel tree. It performs checks against the current set of loaded modules before proposing changes. All paths remain additive and respect the documented load guard for t3.micro instances. This approach keeps the implementation compact while preparing the ground for stdlib package sets.

<!-- drafted by the CIOS dev queue (job #4818, model tier large); merged on green CI, reported -->
## SEAL package manager dependency resolver spec

The SEAL package manager dependency resolver operates only on paper and testnet environments. It resolves package dependencies for CIOS kernel modules without accessing mainnet, real wallets, keys, or live services. The resolver uses the cios-model as primary inference path. On failure it falls back first to gemini, then groq, then openrouter, and finally a local instance. All resolution steps remain additive and produce only new documentation or configuration entries in the queue directory. The design follows observed success patterns from test_vectors and avoids classes that produced repeated junk output. Output stays within strict length limits, uses plain ASCII punctuation, and contains no code fences or redundant sections. Each dependency graph is validated against existing kernel sources such as vfs, proc, and shell before any entry is recorded. The resolver records outcomes only after verification that the proposed package set compiles under freestanding C11 constraints. This approach minimizes token waste and ensures every generated line contributes directly to a usable, merge-ready document.
