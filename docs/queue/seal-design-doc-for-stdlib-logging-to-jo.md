# Seal Design Doc For Stdlib Logging To Jo

<!-- drafted by the CIOS dev queue (job #5700, model tier large); merged on green CI, reported -->
## SEAL: Design doc for stdlib logging to journal hook

This document specifies the integration contract for routing standard library logging calls into the CIOS journal subsystem. The design targets kernel sources in the 0.99.0 release and limits scope to freestanding C11 components. Logging from console, shell, and service modules will forward selected output through cios_journal_log while preserving existing console behavior. The contract requires that all messages remain within the journal ring buffer limits and that no additional runtime allocations occur during the handoff. Integration occurs only on paper or testnet configurations. Remote model selection follows the ordered fallback of gemini, groq, openrouter, then local inference. Host gate verification and test passage must complete before any merge. The resulting change stays additive and produces a recountable unified diff. Total document length remains between 120 and 300 words with plain ASCII punctuation only.
