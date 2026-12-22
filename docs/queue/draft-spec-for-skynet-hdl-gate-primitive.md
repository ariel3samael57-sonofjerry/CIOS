# Draft Spec For Skynet Hdl Gate Primitive

<!-- drafted by the CIOS dev queue (job #7115, model tier mid); merged on green CI, reported -->
## Draft Spec for Skynet HDL Gate Primitives (ENGRES)

The Skynet HDL gate primitive specification defines the hardware description semantics for logic synthesis within the CIOS electronic design automation pipeline. Implemented in freestanding C11 alongside kernel/engres.c, each gate primitive models atomic combinatorial operations including AND, OR, XOR, and inverted stages without dynamic memory allocation or floating-point dependency. Primitive verification occurs entirely in paper simulation or local testnet environments. Mainnet operations, private keys, and real wallet execution are strictly disallowed.

The primitive runtime interface provides fixed-latency evaluations to ensure deterministic gate-level timing. Inputs map to discrete multi-bit registers, and outputs resolve through static look-up structures that adhere to structural dimensional checks. Model evaluations invoke cios-model routing across the designated fallback chain, passing from Gemini to Groq, then OpenRouter, and finally to local targets when network deadlines expire.

Acceptance requires concrete logic implementations within the synthesis target rather than placeholder stubs or structural scaffolding. Functional assertions must verify truth-table equivalence across all input vector permutations, ensuring tests fail if primitive mappings are absent or corrupted. Verification evidence requires host gate execution logs and unified diff confirmation showing green CI status. All primitive state transitions maintain full isolation from live network interfaces, preserving deterministic verification on memory-constrained platforms.
