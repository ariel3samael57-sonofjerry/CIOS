# Define Experiment Metadata Schema For Re

<!-- drafted by the CIOS dev queue (job #5508, model tier large); merged on green CI, reported -->
## Define experiment metadata schema for research kit

The research kit requires a consistent metadata schema to record every experiment run under paper or testnet conditions. Each record begins with a unique experiment identifier, timestamp, and target milestone drawn from the scheduler scores. Model selection follows the ordered fallback chain of cios-model, gemini, groq, openrouter, and local only when prior options are unavailable. Dataset references list source paths, hash values, and size without embedding any live credentials or keys.

Parameter blocks capture kernel configuration choices such as heap size, scheduler policy, and driver selections from the listed source modules. Outcome fields store success indicators, fitness values, and call counts while remaining strictly within test vectors and simulated environments. Validation steps require the host gate and all associated tests to pass before any record is accepted into the permanent log. Schema updates remain additive and preserve prior entries to maintain traceability across the 198 logged job outcomes. This structure supports incremental refinement of research workflows without introducing redundant data or external dependencies.
