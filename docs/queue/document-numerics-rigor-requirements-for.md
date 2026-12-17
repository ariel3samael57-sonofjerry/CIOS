# Document Numerics Rigor Requirements For

<!-- drafted by the CIOS dev queue (job #1567, model tier mid); merged on green CI, reported -->
## Numerics Rigor Requirements for CIOS Engineering Research Kit

CIOS operates in a freestanding C11 environment without standard library math support. All numeric computation must be deterministic, overflow-safe, and architecture-independent across x86-64, aarch64, and riscv64 targets.

Integer arithmetic in the kernel uses explicit width types (uint32_t, uint64_t, size_t) with checked operations for allocation sizes, page-frame counts, and network packet lengths. The physical memory manager (pmm.c, pmm_portable.c) validates frame arithmetic against kernel bounds (_kernel_start, _kernel_end) before committing mappings. Virtual memory calculations in vmm.c use shift-based page-index math with explicit masking to prevent sign-extension errors on 64-bit pointers.

Network stack checksums (tcp.c, udp.c, ipv4.c, update_sig.c) implement RFC-compliant ones-complement addition with carry folding using 32-bit accumulators. The CRC32-IEEE routine in update_sig.c uses a precomputed table with byte-wise processing to avoid data-dependent timing variation.

Block device drivers (virtio_blk.c, virtio_blk_pci.c, nvme.c, block.c) convert between 512-byte logical sectors and 4 KiB physical pages using division and multiplication checked against device capacity limits. The NVMe driver validates LBA ranges against namespace size before issuing commands.

Scheduler time accounting (sched.c, lapic.c, pit.c) uses 64-bit tick counters with explicit frequency scaling to nanoseconds. Random number generation (random.c) combines RDRAND with a software LFSR fallback, both producing full-width 64-bit entropy.

All numeric constants use ULL or U suffixes. No floating-point operations exist in the kernel image. Compilation flags enforce -fno-builtin -ffreestanding -Woverflow -Wshift-count-overflow across all architectures.

<!-- drafted by the CIOS dev queue (job #3990, model tier large); merged on green CI, reported -->
## Document numerics rigor requirements for CIOS engineering apps

Prior ODE and linalg work exposed repeated gaps in floating point stability, matrix conditioning checks, and step size validation. All engineering applications must enforce explicit error bounds, residual monitoring, and cross checks against reference implementations before any result is accepted. Paper or testnet execution is required at every stage. No mainnet activity, real wallets, keys, or live orders are permitted under any condition.

Numerical routines shall use cios-model with the ordered fallback chain of gemini, groq, openrouter, and local only when remote options are unavailable. Each computation must log input ranges, observed condition numbers, and achieved tolerance. Gap reports from earlier sessions showed missing validation of singular values and absence of adaptive step control in ODE solvers. Future work must close these gaps by requiring documented test vectors and automated comparison against known analytic solutions. All changes remain additive and must preserve existing kernel interfaces.

<!-- drafted by the CIOS dev queue (job #7698, model tier large); merged on green CI, reported -->
## Numerics Rigor Requirements for Future CIOS Contract Math

This section defines engineering standards for numeric logic in CIOS contract math modules. All work remains paper-only or testnet. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Model selection follows the ordered fallback chain of cios-model, then gemini, then groq, then openrouter, then local execution. 

Numeric implementations must contain complete, executable logic inside the target file. Stubs, comment placeholders, or scaffolding changes are rejected. Every change requires tests that fail before the edit and pass after it. Host gate verification plus full CI passage supply the final acceptance evidence. Test output logs and the exact unified diff must accompany each submission. 

Documents and patches stay within 120 to 300 words, begin with a level-two heading, and use only plain ASCII punctuation. No code fences appear. Changes follow additive drive rules and respect the t3.micro load guard. Mid-remote paths are preferred when prior replies produced junk output. A submission is complete only after host gate and test confirmation.

<!-- drafted by the CIOS dev queue (job #15039, model tier large); merged on green CI, reported -->
## Document numerics rigor requirements for CIOS contracts

CIOS contracts must implement real numeric logic using fixed-point or integer arithmetic for all calculations that affect outcomes. Floating-point operations require explicit bounds checks and rounding mode documentation. Every contract file must contain executable functions that perform the core computation rather than stubs or comments. Tests must exercise those functions and must fail when the implementation is absent or incorrect. 

Paper or testnet execution is required at all times. No mainnet activity, real wallets, keys, or live orders are permitted. The cios-model chain with gemini, groq, openrouter, and local fallback supplies the engineering review. Acceptance occurs only after host gate verification, CI passage, and submission of both test output and the exact unified diff that introduced the logic. Changes must remain minimal, apply cleanly, and avoid any scaffolding. All evidence must demonstrate that the numeric behavior matches the documented specification without external dependencies.
