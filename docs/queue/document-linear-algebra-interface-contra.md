# Document Linear Algebra Interface Contra

<!-- drafted by the CIOS dev queue (job #7389, model tier large); merged on green CI, reported -->
## Linear Algebra Interface Contract for Future Simulators

This engineering research document specifies the linear algebra interface contract that future simulators must follow inside the CIOS kernel. The contract covers matrix and vector primitives needed for multi-objective fitness evaluation, regime detection, and Monte Carlo robustness checks performed exclusively on paper or testnet data. All operations stay within freestanding C11 modules under the kernel directory and avoid any external dependencies or live network access.

The interface requires fixed-point representations for matrix multiplication, vector dot products, and basic decomposition routines that support expected shortfall and momentum calculations. Implementations must return deterministic results across x86-64, aarch64, and riscv64 targets. Simulators built against this contract integrate with existing evolve and paper fitness modules through well-defined entry points that accept only synthetic or historical test vectors.

Acceptance criteria demand complete executable logic inside the target file, passing host gate checks, and CI results that show test failures before the change and clean passage afterward. Documentation generation follows the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. Evidence consists of test output logs and the minimal unified diff that introduces the contract without altering unrelated kernel paths.
