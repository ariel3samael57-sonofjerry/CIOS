# Document Skynet Hdl Stub Interface For C

<!-- drafted by the CIOS dev queue (job #14045, model tier large); merged on green CI, reported -->
## Skynet HDL Stub Interface for Circuit Simulation

This paper-only research document describes the Skynet HDL stub interface used for circuit simulation inside the CIOS kernel. The interface builds on the fixed-point equality helper in kernel/skynet_fp.c and supplies entry points for HDL model loading, signal tracing, and result comparison. All operations remain confined to test vectors and synthetic workloads. No mainnet activity, live orders, or external keys are involved at any stage.

The design follows the documented fallback chain: cios-model first, then gemini, groq, openrouter, and finally a local stub. Each path returns identical observable behavior for the same input vector set. Acceptance requires that real comparison logic executes inside the target function, that existing tests fail when the logic is removed, and that both host gate checks and CI remain green. Evidence consists of captured test output together with the minimal diff that introduces the change.

The interface exposes three plain C functions that accept pre-allocated buffers and return status codes. Buffer sizes are fixed at compile time to avoid dynamic allocation during simulation runs. All timing and state updates stay inside the freestanding C11 environment already present in kernel/. Future extensions will add only new vector files under the same constraints.
