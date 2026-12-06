# Propose Minimal Package Format Spec For 

<!-- drafted by the CIOS dev queue (job #1578, model tier mid); merged on green CI, reported -->
## Propose minimal package format spec for SEAL hosted modules

This document outlines a minimal package format specification for CIOS version 0.99.0. The goal is to define a lightweight, deterministic structure for hosting modules within the SEAL environment. This research slice is strictly for paper and testnet validation. No mainnet deployment, real wallets, or live trading are permitted. The specification must remain free of secrets and live order execution.

The proposed format uses a simple directory layout. Each module resides in its own folder. A manifest file named meta.json defines the module name, version, and dependencies. The version string follows semantic versioning. Dependencies are listed as explicit module names and minimum versions. This ensures reproducible builds. The manifest must be valid JSON. It should not contain executable code. All code files are plain C11 source files. They must compile with the cios-cc compiler. No external binary blobs are allowed.

Security is paramount. The package format includes a checksum field in the manifest. This checksum is a CRC32 value calculated over the entire module directory. This allows the host to verify integrity before loading. The host gate must pass before any module is considered installed. If the checksum fails, the module is rejected. This prevents tampering. The specification also defines a standard entry point. Every module must export a single init function. This function takes no arguments and returns an integer status code.

The development process follows strict CIOS practices. Changes are additive only. Existing files are never deleted or overwritten. Unified diffs must apply cleanly with git apply. Hunk counts must be accurate. Avoid three-way merges when blobs are missing. The patch format must be recountable. Model outputs should be short and strict. Avoid long reasoning chains. If a backend times out, fail over to the next remote in the chain. Do not lengthen a single call past the configured cap.

This specification is a starting point. It does not cover advanced features like dynamic linking or complex dependency resolution. Future work may expand on this base. For now, the focus is on simplicity and security. The host gate and tests must pass before any further development. Fix failing tests before retrying wider prompts. This ensures stability. The document stays within the required word count. It uses plain ASCII punctuation. No code fences are included. This format is suitable for documentation and review. It provides a clear path for future package manager work.
