# Seal Specify Units Aware Numeric Literal

<!-- drafted by the CIOS dev queue (job #12671, model tier large); merged on green CI, reported -->
## SEAL: Specify units-aware numeric literal syntax

SEAL introduces units-aware numeric literals to enforce dimensional safety during compilation and runtime checks in the CIOS kernel. The syntax attaches explicit unit tags to numeric values so that operations mixing incompatible dimensions trigger compile-time rejection or logged warnings in test environments. This design targets paper-only and testnet validation paths with no exposure to live systems or external keys.

The literal form separates magnitude from unit identifier through a reserved separator that the SEAL parser recognizes without altering existing C11 freestanding sources. Unit resolution occurs via a static table loaded at kernel initialization from kernel sources such as kernel/slab.c and kernel/vfs.c. Mismatched units in arithmetic expressions produce deterministic failure markers that feed into the existing journal and panic paths.

Implementation requires a minimal extension to the bytecode interpreter in kernel/bytecode_syscall.c and the expression evaluator inside kernel/cc.c. Test coverage must exercise both valid same-unit reductions and cross-unit rejections, with failures observed before the change and passes recorded after. The feature remains additive, preserving all prior call graphs and memory layouts. CI runs on the t3.micro guard confirm green status only after the new tests execute without regression in heap or scheduler behavior.
