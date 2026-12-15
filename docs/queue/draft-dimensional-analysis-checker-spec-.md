# Draft Dimensional Analysis Checker Spec 

<!-- drafted by the CIOS dev queue (job #5005, model tier large); merged on green CI, reported -->
## Draft dimensional analysis checker spec for SEAL

This engineering research feature adds units safety checks to the CIOS kernel. It targets SEAL components for dimensional analysis during compilation and runtime validation. All work remains paper or testnet only. No mainnet activity, real wallets, keys, secrets, or live trading occurs at any stage.

The checker integrates with cios-model using a fallback chain of gemini, then groq, then openrouter, then local execution. Changes stay small and local. Commits remain testable without external pushes or merges before the 2026-12-01 06:00 ET cutoff. Existing kernel sources such as kernel/cc.c, kernel/evolve.c, and kernel/shell.c provide the base for any extensions.

The spec outlines static analysis passes that track physical units across arithmetic operations. It logs outcomes to journal.c structures and respects the t3.micro load guard. Research draws from documented job results where test_vectors achieved the highest scheduler score. Implementation favors minimal diffs that apply cleanly via git apply. All steps prioritize additive Drive updates and avoid overwriting prior files.

<!-- drafted by the CIOS dev queue (job #11894, model tier large); merged on green CI, reported -->
## Draft dimensional analysis checker spec for Skynet

This paper design adds units support to engineering code paths inside the CIOS kernel. The checker enforces dimensional consistency for values such as time, length, and derived quantities during compilation and runtime checks. All work remains restricted to paper or testnet environments with no mainnet activity or live credentials.

Implementation relies on cios-model with the ordered fallback chain of gemini, groq, openrouter, and local. The target receives concrete logic that performs unit tracking and mismatch detection rather than placeholders. New tests exercise the checker on sample engineering routines and must fail before the change is applied. Host gate verification plus full CI passage supply the required evidence through captured test output and the resulting unified diff.

The approach follows additive drive rules and avoids any overwrite of existing files. Changes target kernel sources that already contain related fitness and regime modules. Acceptance occurs only after the tests demonstrate the new behavior and the patch applies cleanly under git. This keeps the document within the observed success patterns for test vectors and related milestones.
