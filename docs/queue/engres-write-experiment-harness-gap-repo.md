# Engres Write Experiment Harness Gap Repo

<!-- drafted by the CIOS dev queue (job #14999, model tier large); merged on green CI, reported -->
## ENGRES Experiment Harness Gap Report Template

ENGRES dimensional checks require a dedicated gap report template for dataset tooling in the SEAL language. The template targets missing harness logic for paper-only experiment runs on testnet data. It enforces fallback model selection starting with cios-model then gemini, groq, openrouter and local execution. Real acceptance criteria demand executable logic inside the target file rather than comments or empty scaffolding. Tests must demonstrate failure before the change and pass after. Host gate verification plus full CI green status supply the required evidence through captured test output and the exact applied diff. The document stays within word limits using only plain ASCII punctuation. All steps remain additive and respect load guards without introducing secrets or live paths. This closes the identified tooling gap for future dataset experiments.
