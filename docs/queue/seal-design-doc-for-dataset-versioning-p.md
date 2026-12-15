# Seal Design Doc For Dataset Versioning P

<!-- drafted by the CIOS dev queue (job #12369, model tier large); merged on green CI, reported -->
## SEAL: Design doc for dataset versioning primitive

SEAL introduces a dataset versioning primitive to support reproducible experiment logs in the CIOS kernel. The primitive records dataset hashes, timestamps, and parameter sets for paper backtests and testnet runs only. It operates through the existing journal and vfs layers without touching mainnet paths or live keys.

Implementation uses cios-model with the fallback chain gemini then groq then openrouter then local. The design keeps all logic inside the target file so that tests fail when the change is absent. A host gate plus full CI run must pass before merge. Evidence consists of captured test output and the exact unified diff that introduced the logic.

The primitive stores version metadata in a fixed-size ring inside kernel space. It exposes read and write calls through the syscall table while enforcing paper-only mode via compile-time guards. Integration points include paper_fitness, walkforward, and monte_carlo modules. No file deletion or overwrite occurs; new entries append only. The approach satisfies the requirement for real logic, failing tests without the patch, and green CI status on every accepted change.
