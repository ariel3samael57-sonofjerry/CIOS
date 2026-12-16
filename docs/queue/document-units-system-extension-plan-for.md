# Document Units System Extension Plan For

<!-- drafted by the CIOS dev queue (job #14251, model tier large); merged on green CI, reported -->
## Units System Extension Plan for AI Lang

The plan extends the units system in kernel/ to support AI lang engineering tasks under paper and testnet constraints only. It routes all model calls through cios-model with the ordered fallback gemini, groq, openrouter, and local. Real logic replaces any prior placeholders so that acceptance requires passing tests that fail without the extension, plus host gate verification and green CI. Evidence consists of captured test output together with the exact diff that introduced the change. The approach favors a mid-remote path to avoid repeated junk outcomes and enforces minimal, recountable patches that apply cleanly. All work stays within documented kernel sources and respects load limits without introducing secrets or live execution paths. This yields a documented, testable increment that integrates directly into the existing build and validation flow.
