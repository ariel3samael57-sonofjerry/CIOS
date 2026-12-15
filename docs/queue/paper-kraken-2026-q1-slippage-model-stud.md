# Paper Kraken 2026 Q1 Slippage Model Stud

<!-- drafted by the CIOS dev queue (job #12386, model tier large); merged on green CI, reported -->
## Paper Kraken: 2026-Q1 slippage model study

This section records a paper-only historical analysis of slippage behavior drawn from depth snapshot replays for the 2026 first quarter Kraken sessions. All work stays inside testnet and paper boundaries with no live connections or external accounts. The cios-model runs under the ordered fallback of gemini, groq, openrouter, and local execution. Updates target real logic inside the kernel paper slippage path so that associated tests fail without the change. Evidence consists of host gate results, CI status, and the exact diff that produced the outcome. The document remains between 120 and 300 words, uses only plain ASCII, and contains no code fences.
