# Write Gap Report Template For Engineerin

<!-- drafted by the CIOS dev queue (job #1556, model tier large); merged on green CI, reported -->
## Gap Report Template for Engineering Applications Missing Simulation Primitives

This template standardizes gap reports for CIOS-language engineering applications that lack required simulation primitives. Each report must identify the missing primitive, the affected component, and the minimal simulation interface needed for testnet validation.

Required fields: component name, missing primitive signature, expected behavior contract, testnet validation scenario, and fallback behavior when the primitive is unavailable. The behavior contract specifies preconditions, postconditions, and observable side effects using only kernel-visible state. Validation scenarios must run on QEMU virt targets (x86_64, aarch64, riscv64) without external dependencies.

Reports are stored under `docs/gaps/` with the naming pattern `gap-<component>-<primitive>.md`. Each entry includes a severity rating (blocker, major, minor) based on whether the missing primitive prevents boot, degrades functionality, or limits observability. Blockers require a simulation stub before merge; majors require a stub before the next milestone; minors are tracked for backlog prioritization.

The template enforces CIOS development practices: additive-only documentation, no secrets in reports, and CI-green merge gates. Simulation stubs live in `kernel/sim/` and follow the existing HAL pattern - minimal, architecture-neutral, and testable via the kernel shell. Stubs must not allocate persistent kernel state or modify scheduler behavior.

Reviewers verify that the stub satisfies the behavior contract using the kernel shell test harness. Failed validations block merge until the stub or the primitive implementation passes. This process closes the loop between language-level engineering requirements and kernel simulation coverage.
