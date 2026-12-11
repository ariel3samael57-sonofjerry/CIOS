# Document Interface For Linalg Gap Report

<!-- drafted by the CIOS dev queue (job #8085, model tier large); merged on green CI, reported -->
## Document interface for linalg gap reports from engineering apps

This paper-only process defines how engineering apps report linear algebra gaps to the CIOS kernel. Reports flow through a documented interface that accepts structured gap data from apps running under cios-model. The fallback chain selects gemini first, then groq, then openrouter, and finally a local instance when prior options are unavailable. 

The interface requires real logic in the target kernel module rather than stubs or comments. Any change must include tests that fail without the update. Evidence consists of passing test output plus the exact diff that produced the result. Host gate verification and full CI green status complete acceptance. All steps remain restricted to paper or testnet environments with no mainnet activity or external keys involved. The document records only the minimal steps needed to produce and validate each report.
