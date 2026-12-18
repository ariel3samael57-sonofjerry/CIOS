# Document Numeric Precision Requirements 

<!-- drafted by the CIOS dev queue (job #16204, model tier large); merged on green CI, reported -->
## Numeric Precision Requirements for CIOS Engineering Libraries

CIOS is a freestanding kernel written in C11 and targets a variety of architectures (x86-64, aarch64, riscv64). All engineering libraries must use deterministic, bounded-precision arithmetic to guarantee reproducible results across builds and testnet runs.

* **Fixed-point over floating-point** - Core financial calculations (e.g., fitness, risk, Monte-Carlo) are implemented with 32- or 64-bit fixed-point types. This avoids nondeterministic rounding differences between hardware FP units and ensures identical outcomes on QEMU, real hardware, and CI runners.

* **Integer scaling factor** - A global scaling constant (typically 10) is applied to represent fractional values. All library functions must document the required scale and enforce it on input and output. Conversions between scaled integers and double are limited to test-only helpers and must be guarded by `#ifdef TESTNET`.

* **Overflow protection** - Functions that multiply two scaled values must perform the operation in a wider type (e.g., `uint64_t` for 32-bit inputs) before re-scaling. Assertions are enabled in debug builds to catch unexpected overflow.

* **Deterministic RNG** - Pseudo-random generators use a fixed seed (`0x123456789abcdef0ULL`) and deterministic algorithms (`rdrand` fallback). Results must be repeatable across runs; any change to the seed or algorithm requires a test-vector update.

* **Precision validation** - Each library includes a `*_precision_test.c` unit test that checks the maximum absolute error against a reference implementation. The CI pipeline fails if any test exceeds the allowed epsilon (typically 1e-6 of the scaled unit).

Adhering to these rules guarantees that numerical results are portable, reproducible, and safe for the paper-only trading models that CIOS supports.
