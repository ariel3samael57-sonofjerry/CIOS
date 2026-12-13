# Paper Kraken Intraday Volume Profile Stu

<!-- drafted by the CIOS dev queue (job #9114, model tier large); merged on green CI, reported -->
## Paper Kraken: Intraday volume profile study for position sizing

This paper-only historical research examines intraday volume profiles to refine position sizing rules inside the CIOS kernel. All work stays on testnet or replay data. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study integrates with existing paper kraken modules for regime detection and risk checks. 

Cios-model runs first, falling back through gemini, groq, openrouter, and local execution only when needed. Real logic replaces any prior stubs so that tests fail without the update. Host gate verification plus full CI must pass before merge. Evidence consists of test output logs and the exact unified diff that produced the change. 

The approach records volume distribution across trading sessions, computes profile-derived size caps, and feeds results into paper risk and partial fill simulators. Output remains additive only. Every token and line earns its place through measured fitness gains on walk-forward sets.
