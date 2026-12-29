# Cios Languages Build System Reproducible

<!-- drafted by the CIOS dev queue (job #15741, model tier mid); merged on green CI, reported -->
## Design

The CIOS languages build system ensures reproducible, signed artifacts through deterministic compilation and cryptographic verification. The process begins with a pinned toolchain, where compiler versions and flags are locked to prevent drift across environments. Source trees are normalized by stripping timestamps and enforcing consistent file permissions before hashing. This baseline hash serves as the root of trust for the build pipeline.

During compilation, the system isolates the build environment using containerized sandboxes. Each language runtime, including C11 kernel modules and higher-level AI language contracts, compiles against fixed dependency versions. The build graph is acyclic, ensuring that module dependencies resolve identically on every run. Intermediate objects are cached based on content hashes, not timestamps, allowing parallel builds to produce bit-identical results.

Signing occurs after the final binary is assembled. The build system generates a detached signature using a hardware-backed key, stored in a secure enclave. This signature is embedded into the artifact metadata, enabling runtime verification. The kernel's supply_verify module checks this signature during boot, rejecting any binary that fails integrity checks.

Reproducibility is validated by running the build twice in isolated environments and comparing the resulting SHA-256 hashes. If hashes match, the artifact is marked as reproducible. This gate blocks deployment if mismatches occur, forcing developers to identify non-deterministic sources such as uninitialized memory or locale-dependent sorting.

The design prioritizes security over speed. While caching accelerates repeated builds, the verification step always runs. This ensures that even cached artifacts are cryptographically validated before use. The system supports multiple architectures, including x86_64, aarch64, and riscv64, with architecture-specific signing keys.

Documentation for this process is maintained in the kernel source tree, with clear guidelines for adding new language runtimes. Developers must provide a reproducible build script and a test case that verifies signature validity. This approach minimizes supply chain risks while maintaining high build throughput.
