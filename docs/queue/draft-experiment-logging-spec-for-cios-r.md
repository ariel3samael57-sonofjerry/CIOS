# Draft Experiment Logging Spec For Cios R

<!-- drafted by the CIOS dev queue (job #3371, model tier large); merged on green CI, reported -->
## Draft experiment logging spec for CIOS research kit

This section defines dataset tooling for experiment logging inside the CIOS research kit. All activity remains limited to paper or testnet environments. No mainnet access, real wallets, keys, or live orders are permitted at any stage. The design centers on a single logging path that records job outcomes, scheduler scores, and model fallback results without redundant writes or overwrites.

Tooling begins with the cios-model interface. When a request arrives the system tries gemini first, then falls back to groq, then openrouter, and finally a local instance only if prior steps fail. Each attempt records the chosen model, token count, success flag, and elapsed time. Logs store these fields in a compact append-only format that existing kernel journal routines can read.

The specification requires every entry to contain a timestamp, job kind, outcome code, and optional scheduler milestone tag. Entries must stay under a fixed line length to keep storage predictable on t3.micro instances. Validation occurs through the existing doc_target_valid helper before any file is added to the drive. Changes follow the additive-only rule: new log files are created rather than modified in place.

Implementation stays inside kernel/ sources where possible and uses shell scripts only for initial bootstrap. All patches must be supplied as unified diffs that apply cleanly with git apply. The resulting documents remain between 120 and 300 words, begin with a level-two heading, and contain only plain ASCII punctuation. This approach avoids the junk-patch pattern observed in prior runs and keeps output minimal while still capturing the required experiment data.
