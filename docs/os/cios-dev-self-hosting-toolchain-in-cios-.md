# Cios Dev Self Hosting Toolchain In Cios 

<!-- drafted by the CIOS dev queue (job #15357, model tier mid); merged on green CI, reported -->
## Design

The CIOS self-hosting toolchain operates entirely within the kernel environment, eliminating external host dependencies. The core compiler, cios-cc, parses a minimal C subset directly from kernel memory. It generates position-independent code suitable for the target architecture without requiring a separate linker or assembler on the host system. This approach ensures that the build process remains deterministic and isolated from external toolchain variations.

The build pipeline integrates with the kernel's virtual file system to read source files and write object code. The compiler uses the kernel's heap allocator for intermediate data structures, ensuring memory safety within the freestanding C11 environment. No dynamic linking is performed; all symbols are resolved at compile time against the kernel's exported symbol table. This design choice simplifies the runtime environment and reduces attack surface.

Testing occurs in two phases. First, unit tests verify compiler correctness against known valid and invalid inputs. These tests run within the kernel and assert expected parse tree structures and generated code patterns. Second, integration tests compile and execute small kernel modules, verifying that the generated code behaves identically to hand-written equivalents. Both test suites must pass before a build is considered successful.

The CI gate enforces strict validation. It checks that the compiler binary itself is built using the previous version of the toolchain, ensuring bootstrap integrity. It also verifies that no external host tools are invoked during the build process. Any deviation from the self-hosted path triggers a build failure. This design guarantees that the toolchain remains fully contained within the CIOS kernel, maintaining the integrity of the self-hosting claim.
