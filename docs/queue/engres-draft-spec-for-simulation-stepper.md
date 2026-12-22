# Engres Draft Spec For Simulation Stepper

<!-- drafted by the CIOS dev queue (job #4315, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for simulation stepper in Skynet

The simulation stepper provides a paper-only API for controlled execution of kernel and user tasks in Skynet. All operations remain confined to test environments with no connection to live networks or assets. The design centers on incremental step functions that advance a single job or batch while recording state transitions for later review. Each step accepts a job descriptor and returns a status record containing completion flags and resource usage summaries. Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local execution to maintain continuity when primary services are unavailable. The stepper integrates with existing queue and claim modules through narrow interfaces that avoid broad changes to core structures. Documentation and tests accompany every addition so that verification occurs before any further extension. Development follows additive patterns only, with all modifications kept minimal and locally testable. This approach supports repeated refinement cycles while preserving system stability across iterations.

<!-- drafted by the CIOS dev queue (job #16395, model tier mid); merged on green CI, reported -->
## ENGRES: Draft spec for simulation stepper API in AI lang

ENGRES provides a minimal simulation stepper for AI lang contracts targeting future HDL and EDA flows. The module performs dimensional checks on input vectors before each advance step. It operates only on paper or testnet data sets. No mainnet execution, live orders, or real keys are permitted at any stage.

The stepper API exposes a single entry point that accepts a state buffer, step count, and validation mask. Each call updates the buffer in place and returns a status code indicating pass or dimensional mismatch. The implementation reuses the existing five-line dimensional check in kernel/engres.c. Future extensions will add HDL netlist emission and EDA constraint export while remaining inside the freestanding C11 kernel sources.

All development follows the documented CI gate sequence. Changes must produce failing tests before the patch, then passing tests after. Host verification plus CI must both report green. Remote model fallback proceeds through gemini, grok, openrouter, then local only when prior stages time out. Output length stays within configured token budgets. The resulting document records only verified behavior and the exact diff that satisfied the gates.

<!-- drafted by the CIOS dev queue (job #16487, model tier mid); merged on green CI, reported -->
## ENGRES: Draft spec for simulation stepper in SEAL

ENGRES provides a dimensional check module for engineering simulation in the CIOS kernel. The simulation stepper advances SEAL models step by step on paper data sets only. It enforces fixed-point arithmetic and regime filters before each advance. The stepper accepts input vectors of returns, volatility, and drawdown metrics. It applies ENGRES checks to reject dimension mismatches at every step. Paper backtests run under the test_vectors scheduler with host gate validation. Fallback model chain uses gemini then groq then openrouter then local inference when needed. No live orders or mainnet calls occur. The spec requires test output showing failure without the stepper change and success after the minimal patch. CI must remain green. All files stay additive in Drive. The stepper integrates with existing paper fitness and walkforward modules to produce reproducible session results. Evidence consists of the unified diff and logged run outcomes.
