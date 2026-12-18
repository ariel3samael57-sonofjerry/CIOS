# Draft Seal Package Manager Interface Con

<!-- drafted by the CIOS dev queue (job #2336, model tier large); merged on green CI, reported -->
## Draft SEAL package manager interface contract

The SEAL package manager interface contract defines a minimal set of operations for installing, verifying, and removing language packages within the CIOS kernel environment. It supports the hosted language roadmap by exposing a stable set of entry points that language runtimes can call without direct kernel modification. All operations remain restricted to paper or testnet contexts.

The contract requires explicit package manifests that list dependencies, version constraints, and checksums. Resolution occurs through a deterministic process that records outcomes in the kernel journal for later review. Installation succeeds only after verification against the manifest and successful allocation of heap and virtual memory regions.

Removal reclaims resources in reverse dependency order and updates the journal atomically. Error paths return standardized codes that callers can map to user-visible messages. The interface avoids any persistent storage of external credentials or network endpoints beyond the current session.

Fallback model selection follows the documented chain when a primary resolver is unavailable. Each call records its result for scheduler scoring. The design favors additive changes that integrate with existing VFS and procfs structures rather than new subsystems. This keeps the implementation within the established bounds for freestanding C11 code.

<!-- drafted by the CIOS dev queue (job #5660, model tier large); merged on green CI, reported -->
## Draft SEAL package manager interface contract for hosted modules

This document defines the contract for a SEAL package manager that handles hosted modules within the CIOS kernel environment. The interface supports module registration, dependency resolution, and loading for freestanding C11 components in kernel/. All operations remain limited to paper or testnet contexts with no external network calls or persistent state changes outside approved test paths.

The contract specifies entry points for module validation using cios-model as primary with ordered fallback to gemini, groq, openrouter, and local execution. Each hosted module declares its interface through a minimal set of function pointers for initialization, execution, and cleanup. Version checks enforce compatibility with kernel structures such as those in vfs.c and proc.c.

Error handling requires explicit return codes without silent failures. Module metadata stays in plain text form to support direct inspection. The design prioritizes additive changes only and avoids any overwrite of existing kernel files. Integration points align with existing syscall and service layers for consistent dispatch.

Testing occurs through documented stubs that simulate package flows without live deployment. This approach maintains separation between design specification and runtime behavior.
