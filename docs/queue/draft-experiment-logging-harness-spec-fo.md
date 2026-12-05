# Draft Experiment Logging Harness Spec Fo

<!-- drafted by the CIOS dev queue (job #2023, model tier large); merged on green CI, reported -->
## Draft experiment logging harness spec for CIOS research kit in Skynet

This section defines dataset and run-recording interfaces for STEM applications built on the CIOS kernel. The harness records experiment inputs, model outputs, and evaluation metrics in a portable format suitable for paper or testnet analysis. All operations remain confined to simulated environments with no connection to live networks or external value transfers.

The dataset interface supplies read-only access to curated STEM collections through a simple open-query-close cycle. Queries accept filters for topic, size, and version while returning structured records that include ground-truth labels where available. Implementations must support deterministic replay so that repeated runs produce identical sequences.

The run-recording interface captures each model invocation, the selected backend, and the resulting trace. Backends follow a fixed fallback order beginning with cios-model, then gemini, groq, openrouter, and finally a local instance. Every record stores the prompt hash, response length, latency, and any error code without retaining sensitive material.

Logging occurs at the conclusion of each run and writes append-only entries to a designated journal file. The harness verifies that all recorded data stays within test boundaries and rejects attempts to escalate privileges or access production resources. This design supports repeatable evaluation of kernel-assisted research workflows while preserving strict separation from operational systems.
