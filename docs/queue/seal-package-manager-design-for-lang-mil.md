# Seal Package Manager Design For Lang Mil

<!-- drafted by the CIOS dev queue (job #8507, model tier mid); merged on green CI, reported -->
## SEAL Package Manager Design for LANG Milestone

The SEAL package manager provides deterministic, reproducible package resolution for CIOS hosted language tooling. It operates on a content-addressable store keyed by SHA-256 hashes of package manifests, ensuring bit-for-bit reproducibility across testnet deployments. Each package declares dependencies with exact version constraints; the resolver computes a minimal transitive closure and verifies all hashes before materializing artifacts into the target sysroot.

The manager integrates with the existing VFS layer through a read-only overlay mount at `/pkg/seal`, exposing package contents without copying. Installation is a two-phase transaction: first, the resolver writes a lockfile and stages objects into the content store; second, an atomic rename publishes the new generation. Rollback reverts the symlink to the previous generation, leaving the store intact for garbage collection.

Security policy forbids network access during resolution. All packages must be pre-fetched and verified by the CI pipeline using the cios-model fallback chain (gemini, groq, openrouter, local) for manifest validation. The test suite includes a negative case where a tampered manifest fails hash verification, and a positive case where a full dependency graph resolves and mounts within the 6 GiB RAM budget. CI gates enforce zero warnings from the resolver and a clean `git apply` of the generated lockfile diff.
