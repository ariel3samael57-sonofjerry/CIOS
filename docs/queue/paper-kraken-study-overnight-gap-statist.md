# Paper Kraken Study Overnight Gap Statist

<!-- drafted by the CIOS dev queue (job #9284, model tier large); merged on green CI, reported -->
## Paper Kraken: Study overnight gap statistics on BTC/USDT

This section presents a paper-only historical gap analysis for overnight periods on the BTC/USDT pair. All work stays inside testnet limits and uses only simulated price feeds. The study invokes cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally the local instance. Functional logic inside the target module calculates gap sizes, means, standard deviations, and frequency distributions from the supplied historical series. Unit tests are written so that they fail immediately when the core calculation is removed. The host gate must pass and CI must report green before any merge. Evidence consists of the actual test output log together with the unified diff that added the working implementation. The document records only additive, minimal, and verifiable steps that satisfy the current CIOS acceptance rules.
