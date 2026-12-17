# Seal Package Manager Dependency Resolver

<!-- drafted by the CIOS dev queue (job #4165, model tier large); merged on green CI, reported -->
## SEAL package manager dependency resolver design note

The SEAL package manager dependency resolver provides a minimal mechanism to track and satisfy package relations within the CIOS kernel environment. It operates exclusively on paper or testnet data sets and avoids any live network actions or external asset references. The resolver builds a directed graph of declared dependencies and performs a single topological pass to order installation steps. This ordering supports later stdlib integration by ensuring core modules load before optional extensions.

Resolution decisions route through cios-model with an explicit fallback sequence of gemini, groq, openrouter, and local execution. Each step records only the final accepted order and discards intermediate model outputs to limit storage. The design limits output size to the smallest complete list of package identifiers and version constraints. No additional metadata or logs are emitted beyond the required order.

The resolver integrates with existing VFS and journal primitives already present in the kernel tree. It performs checks against the current set of loaded modules before proposing changes. All paths remain additive and respect the documented load guard for t3.micro instances. This approach keeps the implementation compact while preparing the ground for stdlib package sets.
