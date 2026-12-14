# Draft Hdl Gate Level Netlist Emitter Des

<!-- drafted by the CIOS dev queue (job #2726, model tier large); merged on green CI, reported -->
## Draft HDL gate-level netlist emitter design for AI lang

This research document describes a planned gate-level netlist emitter for HDL output inside the AI language tools of CIOS version 0.99.0. The emitter supports future electronic design automation work under paper and testnet rules only. It builds on the minimal C subset compiler present in kernel/cc.c and connects to the portable shell in kernel/shell_port.c for command handling.

The emitter will invoke cios-model through a fixed fallback chain of gemini then groq then openrouter and finally local execution. Output remains limited to plain text netlist descriptions that can be stored additively in the docs/queue directory. No changes affect kernel sources or introduce new binary files.

Design choices favor the smallest complete description that still covers basic gate mapping from AI lang expressions. Integration occurs through existing virtual file system calls and avoids any runtime inference alongside other kernel tasks. Future steps reference observed scheduler scores for test vector jobs to guide incremental additions. All work stays within the documented constraints for CIOS documentation.

<!-- drafted by the CIOS dev queue (job #11350, model tier large); merged on green CI, reported -->
## Draft HDL gate-level netlist emitter design for AI lang (testnet only)

This section outlines a minimal gate-level netlist emitter for future EDA tooling inside AI lang contracts. The emitter targets freestanding C11 sources in kernel/ and produces structural netlists from parsed expressions. It operates only on paper or testnet workloads with no live deployment paths.

The design begins with a single-pass walker over the abstract syntax tree produced by cc.c. Each node maps to a small set of primitive gates stored in a compact adjacency list. Output is emitted as a plain text format that downstream tools can read without additional parsing layers. Fallback model selection follows the documented chain of cios-model, gemini, groq, openrouter, and local execution to ensure consistent generation under varying host conditions.

Acceptance requires the emitter to contain executable logic that alters netlist output when exercised by new test vectors. Existing tests must fail before the change and pass after. The host gate and CI pipeline must remain green. Evidence consists of captured test output together with the exact unified diff that introduced the working emitter.

All development follows additive-only updates to Drive files and unified diffs that apply cleanly with git apply. No secrets, keys, or mainnet references appear in any artifact. The emitter remains a research stub until milestone metrics for test_vectors and build kinds improve beyond current recorded rates.
