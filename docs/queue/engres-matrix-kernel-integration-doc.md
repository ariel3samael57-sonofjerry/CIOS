# Engres Matrix Kernel Integration Doc

<!-- drafted by the CIOS dev queue (job #12018, model tier large); merged on green CI, reported -->
## ENGRES: Matrix kernel integration doc

The ENGRES module supplies a dimensional check for matrix handling inside the CIOS kernel. Integration uses the existing engres.c file to embed the verification step directly into kernel matrix paths. All work stays limited to paper and testnet settings with no external connections or live elements permitted. Requests route through cios-model via the ordered fallback of gemini, groq, openrouter, and local execution. Acceptance demands complete functional logic in the target file, tests that only pass after the edit, and confirmation from host gate plus CI. Supporting evidence includes test output logs together with the exact change record. The process applies current development rules to produce compact, verifiable updates that avoid repeated or incomplete submissions. Kernel sources remain in the kernel directory as freestanding C11 implementations. This yields a stable integration point for dimensional safety checks without excess structure.
