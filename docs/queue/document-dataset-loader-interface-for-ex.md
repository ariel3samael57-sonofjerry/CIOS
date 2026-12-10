# Document Dataset Loader Interface For Ex

<!-- drafted by the CIOS dev queue (job #6040, model tier large); merged on green CI, reported -->
## Dataset Loader Interface for Experiment Tooling in SEAL

The dataset loader interface supports experiment tooling in the SEAL paper-only research kit. It defines entry points for ingesting structured data from kernel sources such as monte carlo generators, fitness evaluators, and regime detectors. The interface routes requests through the cios-model fallback chain of gemini, groq, openrouter, and local execution. Real logic performs hash verification, sequence tracking, and bounded memory allocation without stubs or scaffolding. Tests exercise the loader directly and fail when the implementation is absent. All changes require host gate review plus green CI results before merge. Evidence includes captured test output and a minimal unified diff that applies cleanly to the target file. Development stays additive, respects load limits on t3.micro instances, and avoids any mainnet, wallet, or live-order references. The loader integrates with existing journal and observe modules for traceable experiment runs.
