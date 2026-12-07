# Draft Experiment Log Format For Cios Res

<!-- drafted by the CIOS dev queue (job #3236, model tier large); merged on green CI, reported -->
## Draft experiment log format for CIOS research kit in SEAL

This section defines the dataset tooling spec for experiment logs in the CIOS research kit under SEAL. All activity remains restricted to paper or testnet environments with no mainnet access, real wallets, keys, secrets, or live starts permitted. Logs record kernel component outcomes from sources such as kernel/claim.c, kernel/evolve.c, and kernel/scheduler metrics without altering any existing files.

Entries follow a fixed structure that captures job kind, success count, failure count, and milestone scores drawn directly from observed data. Each record notes the model chain in use: cios-model with ordered fallback to gemini, then groq, then openrouter, then local execution. Timestamps, token counts, and result hashes appear in plain text lines for later analysis.

The format supports additive updates only and requires plain ASCII punctuation throughout. It avoids any code fences or redundant sections to keep total length between 120 and 300 words. Logs enable comparison against historical tallies such as 198 total jobs and specific kind success rates while remaining compatible with future SEAL tooling runs on the listed kernel modules.
