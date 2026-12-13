# Paper Study Of Weekend Gap Fill Rates On

<!-- drafted by the CIOS dev queue (job #9607, model tier large); merged on green CI, reported -->
## Paper study of weekend gap fill rates on major Kraken pairs

This section documents a paper-only historical data analysis of weekend gap fill rates across major pairs on Kraken exchange records. The work uses archived price series from prior periods and applies fixed statistical routines inside the CIOS kernel to measure open-to-close gaps and subsequent fill percentages. All processing stays within test vectors and local replay buffers. No live feeds, order placement, or external accounts are involved at any stage.

The study follows the documented fallback chain for model calls: cios-model first, then gemini, groq, openrouter, and local execution last. Each run records input hashes, parameter sets, and output metrics in the journal for later verification. Acceptance requires that the core calculation logic executes without stubs and that existing tests report failure when the new routine is removed. Host gate checks and continuous integration must both pass before the change is merged.

Results are stored as plain text summaries and simple numeric tables. The approach records gap size, fill time in hours, and pair-specific rates while respecting the t3.micro load limit. Evidence consists of test output logs and the exact unified diff that introduced the logic. The document remains between 120 and 300 words and uses only plain ASCII punctuation.
