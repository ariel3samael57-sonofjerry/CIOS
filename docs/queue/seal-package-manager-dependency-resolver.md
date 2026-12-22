# Seal Package Manager Dependency Resolver

<!-- drafted by the CIOS dev queue (job #7163, model tier mid); merged on green CI, reported -->
## SEAL package manager dependency resolver design

The SEAL package manager dependency resolver operates exclusively on paper or testnet environments, adhering strictly to CIOS kernel requirements. It leverages the cios-model for initial dependency resolution, falling back sequentially to gemini, groq, openrouter, and finally a local execution if necessary. The resolver constructs a directed graph of declared dependencies and performs a topological sort to determine the correct installation order. This ensures that core modules are loaded before optional extensions, facilitating seamless integration with the stdlib.

All resolution steps are additive, producing only new documentation or configuration entries in the queue directory. The design is constrained to avoid any live network actions or external asset references, ensuring that the resolver remains lightweight and secure. The resolver validates each dependency graph against existing kernel sources such as vfs, proc, and shell before recording outcomes. Only verified package sets that compile under freestanding C11 constraints are considered valid, minimizing token waste and ensuring the generated content is both functional and merge-ready.
