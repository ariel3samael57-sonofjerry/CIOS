# Document Skynet Fixed Point Numeric Inte

<!-- drafted by the CIOS dev queue (job #4895, model tier large); merged on green CI, reported -->
## Skynet Fixed-Point Numeric Interface Contract

The Skynet fixed-point numeric interface provides a stable contract for integer-based arithmetic within the CIOS kernel. It supports calculations that require precision without relying on floating-point hardware. All operations remain confined to paper or testnet environments. No mainnet activity, real wallets, keys, or live trading occurs under any circumstances.

The interface defines entry points for addition, subtraction, multiplication, and division on fixed-point values. Scaling factors are fixed at compile time to ensure deterministic results across x86-64, aarch64, and riscv64 targets. Callers supply integer numerators and denominators along with an explicit scale parameter. Results are returned as scaled integers with explicit overflow indicators.

Kernel modules such as the scheduler, risk budget allocator, and paper fitness evaluators invoke this contract for consistent numeric handling. The contract rejects any attempt to introduce external dependencies or runtime secrets. Fallback model selection follows the defined chain of gemini, groq, openrouter, and local execution when numeric validation jobs are processed.

Documentation for the interface is generated through the doc target and validated against existing source files. Changes stay minimal and testable. All numeric results are logged through the journal for later review. The contract guarantees that every token and every operation earns its place by contributing directly to verifiable outcomes.
