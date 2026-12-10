# Draft Interop Contract Between Skynet An

<!-- drafted by the CIOS dev queue (job #5468, model tier large); merged on green CI, reported -->
## Draft interop contract between Skynet and SEAL logging

This paper-only interface defines a minimal logging contract for Skynet and SEAL components inside the CIOS kernel. All exchanges remain restricted to test vectors and simulated runs. No live networks, wallets, or external keys are referenced or required.

Skynet emits structured events through the existing journal and observe rings. SEAL receives those events via a shared sequence counter and applies deterministic filters before writing to the ring buffer. Each record carries a fixed header with timestamp, source identifier, and outcome class. Receivers must acknowledge within the current scheduler slice or the entry is dropped.

Fallback model selection follows the ordered chain gemini, groq, openrouter, then local. The contract requires that any model call succeed on the first remote before attempting the next. Host-gate verification runs after every batch. Only records that pass the gate are retained for later analysis.

The interface stays additive. Existing kernel files receive no deletions or overwrites. All new behavior is expressed through the documented ring and sequence mechanisms already present in observe.c and journal.c. Changes become final only after the host gate and associated test vectors report green status.
