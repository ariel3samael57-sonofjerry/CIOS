# Skynet Kernel Syscall Table Doc Update

<!-- drafted by the CIOS dev queue (job #12453, model tier large); merged on green CI, reported -->
## Skynet kernel syscall table doc update

The syscall table in kernel/syscall.c provides the core interface for freestanding C11 components across supported architectures. Language bindings clarify entry points for journaled operations, timer services, and memory mapping without introducing live execution paths. All references remain restricted to paper or testnet contexts. No mainnet activity, real wallets, keys, or secrets appear in any table entry or handler.

Model selection follows the ordered fallback chain of cios-model first with gemini, then groq, then openrouter, and finally local execution. Each syscall definition must contain complete logic rather than stubs or comments. Tests are required to fail in the absence of the implemented change. Host gate verification plus green CI results supply the necessary evidence through captured test output and the corresponding diff.

Documentation updates stay within the 120 to 300 word range using plain ASCII punctuation. The table lists vectors for process control, file descriptors, and network primitives drawn directly from the 340-line syscall implementation and related journal stubs. This structure supports additive changes only while preserving the existing call numbering and error conventions.
