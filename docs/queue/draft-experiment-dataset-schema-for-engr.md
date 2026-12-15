# Draft Experiment Dataset Schema For Engr

<!-- drafted by the CIOS dev queue (job #12327, model tier large); merged on green CI, reported -->
## Draft experiment dataset schema for ENGRES research kit

The draft schema defines fields for experiment datasets used by engineering applications in the ENGRES research kit. Core entries record job kind, outcome count, success tally, and milestone tags drawn from logged kernel activity. Each record includes a timestamp, architecture target, and test status indicator restricted to paper or testnet runs. Tooling requires the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local execution. Acceptance checks demand functional logic inside the target file, failing tests that pass only after the edit, plus host gate verification and green CI results. Evidence consists of captured test output paired with the exact diff. Documents stay between 120 and 300 words, open with a level-two heading, and employ only plain ASCII punctuation without any fenced sections. Changes remain additive and follow unified diff format when code updates occur.
