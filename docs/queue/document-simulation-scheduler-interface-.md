# Document Simulation Scheduler Interface 

<!-- drafted by the CIOS dev queue (job #2663, model tier large); merged on green CI, reported -->
## Simulation Scheduler Interface for Skynet

The simulation scheduler interface coordinates job dispatch and result logging for Skynet workloads. It accepts job descriptors that specify category, milestone target, and required model chain. Execution begins with cios-model and falls back through gemini, groq, openrouter, and local only when earlier stages are unavailable. All runs stay confined to paper or testnet contexts, recording outcomes without any external network orders or asset movement. The interface exposes functions to submit a job, query its status, and retrieve aggregate success metrics per category. Logged data shows higher completion rates for test-vectors jobs than for smart-contract or documentation tasks. Future stepping work is supported by preserving job state across incremental scheduler cycles. Changes to the interface follow additive-only rules and require green CI status before integration. This keeps the scheduler lightweight while enabling repeated refinement of selection weights.
