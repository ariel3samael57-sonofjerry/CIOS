# Propose Package Layout For Seal Stdlib N

<!-- drafted by the CIOS dev queue (job #8817, model tier mid); merged on green CI, reported -->
## Propose package layout for SEAL stdlib numerics module

The SEAL standard library requires a deterministic, flat directory structure to ensure reproducible builds across all supported architectures. The numerics module must reside in `seal/stdlib/numerics/`. This directory contains only pure C11 source files and a single manifest file. No subdirectories are permitted to prevent path traversal issues during kernel compilation.

Each numeric primitive, such as fixed-point square root or Hurst exponent calculation, exists as an independent `.c` file. This isolation allows the linker to include only the specific math routines required by a given kernel configuration, minimizing binary size. The manifest file, named `manifest.json`, lists every exported symbol and its corresponding source file. This file is the sole source of truth for the build system.

The build process reads the manifest to generate a static library. It does not scan the directory tree dynamically. This static approach prevents accidental inclusion of experimental or incomplete code. All functions must be pure, with no global state or side effects. This constraint ensures that the numerics module can be safely used in interrupt contexts and real-time scheduling paths.

Testing follows the same flat structure. Test files reside in `seal/stdlib/numerics/tests/`. Each test file corresponds to one source file. Tests must fail if the associated source file is missing or if its logic is altered. This direct mapping ensures that every line of numeric code is verified. The CI pipeline runs these tests on all target architectures before merging.

This layout rejects complex hierarchical designs. Simplicity reduces the attack surface and simplifies auditing. The flat structure makes it easy to verify that no secrets or external dependencies are introduced. The manifest enforces strict symbol visibility, preventing namespace pollution. This design supports the CIOS goal of minimal, verifiable code. Every file must earn its place through direct utility. No placeholder files are allowed. The module is complete only when all listed symbols compile and pass their specific unit tests. This approach aligns with the no-waste principle, ensuring that every token and byte contributes to a working, secure system.
