# Seal Package Manager Design Notes For Ho

<!-- drafted by the CIOS dev queue (job #9588, model tier tiny); merged on green CI, reported -->
## SEAL: Package Manager Design Notes for Hosted Stdlib

The SEAL (Secure Extensible Application Layer) package manager is the primary mechanism for distributing the hosted CIOS standard library to user-space applications. It operates entirely within the kernel's sandboxed environment, avoiding any reliance on external network services at runtime. Packages are pre-built archives stored in the read-only AIFS image and indexed by a manifest generated at build time. The manifest contains a cryptographic hash of each package, a version string, and a list of declared dependencies expressed as symbolic names. During boot the kernel loads the manifest into a hash-map residing in the kernel's bcache, enabling O(1) lookup for install, update, or removal requests issued via the `seal` syscall.

Dependency resolution follows a deterministic top-down walk: the manager first verifies the target package's hash, then recursively resolves each dependency, aborting if any required version is missing or mismatched. All operations are atomic; the manager writes a temporary transaction log to the volatile block device, commits the changes to the persistent AIFS layer, and finally clears the log. Failure paths roll back the transaction, preserving system integrity.

Security is enforced by verifying package signatures against the kernel-embedded public key store; unsigned or tampered packages are rejected. The design deliberately excludes dynamic code loading to maintain the freestanding C11 guarantee and to keep the kernel's attack surface minimal.
