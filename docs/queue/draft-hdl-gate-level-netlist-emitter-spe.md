# Draft Hdl Gate Level Netlist Emitter Spe

<!-- drafted by the CIOS dev queue (job #1596, model tier large); merged on green CI, reported -->
## Draft HDL gate-level netlist emitter spec for AI lang

This document outlines the specification for a gate-level netlist emitter within the CIOS AI language subsystem. The goal is to translate high-level AI language constructs into standard Verilog or VHDL netlists for future EDA tooling research. This work is strictly for paper and testnet environments. No mainnet deployment, real wallets, or live trading are permitted. All outputs must remain local and verifiable.

The emitter will parse AI language source files and generate a directed acyclic graph representing logic gates. It will support basic boolean operations, memory elements, and control flow. The output format will be plain text, ensuring compatibility with standard synthesis tools. The system will use the cios-model backend with a fallback chain: gemini, then groq, then openrouter, then local inference. This ensures reliability without relying on a single provider.

Development practices require strict adherence to CIOS standards. Patches must be unified diffs that apply cleanly with git apply. No secrets or keys may be committed. The t3.micro load guard must be respected; local LLM inference must not run alongside evolve processes. Toolchain installations must use the allowlisted installer only.

The specification will include test vectors for basic gate combinations. These tests will run in the CI pipeline. A change is not complete until the host gate and all tests pass. If a backend times out, the system will fail over to the next remote in the chain. This prevents long-running calls that exceed configured caps. The final document will be concise, using plain ASCII punctuation and avoiding code fences. It will serve as a reference for future EDA integration efforts within the CIOS kernel ecosystem.

<!-- drafted by the CIOS dev queue (job #6247, model tier large); merged on green CI, reported -->
## Draft HDL gate-level netlist emitter spec for AI lang (ENGRES)

This document defines the emitter for gate-level netlists in AI language flows under the CIOS kernel. The work remains limited to EDA feature research on paper or testnet setups. No mainnet activity or external keys apply at any stage. The emitter uses cios-model with the ordered fallback of gemini then groq then openrouter then local execution. Acceptance requires actual logic placed in the target without stubs comment placeholders or scaffolding. Tests must fail before the edit and pass after it. The host gate and full CI run must both report green status. Evidence takes the form of captured test output together with the exact diff that produced the result. The existing engres file supplies a dimensional check routine that the emitter must invoke during netlist construction. All changes stay additive and respect the verified merge rule once CI clears. The approach favors the smallest working addition that meets these checks.
