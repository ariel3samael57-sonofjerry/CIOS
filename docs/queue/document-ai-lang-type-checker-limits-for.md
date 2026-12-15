# Document Ai Lang Type Checker Limits For

<!-- drafted by the CIOS dev queue (job #12607, model tier large); merged on green CI, reported -->
## Document AI lang type checker limits for engineering use

The AI lang type checker operates under strict paper-only and testnet constraints for all engineering tasks in CIOS version 0.99.0. No mainnet activity, real wallets, keys, or live orders are permitted at any stage. Access occurs through the cios-model interface with an ordered fallback sequence of gemini, groq, openrouter, and local execution when needed. 

Limits include rejection of stub implementations, comment-only edits, or scaffolding changes. Real logic must reside in the target file, supported by tests that fail in the absence of the modification. Verification requires a passing host gate, green CI status, and explicit evidence consisting of test output plus the exact diff that produced the result. 

Documents remain between 120 and 300 words, begin with a level-two heading, and employ only plain ASCII punctuation without code fences. Changes follow additive drive rules and unified diff formats that apply cleanly via git apply. Mid-remote paths receive preference over local shortcuts when prior outputs have been classified as junk. All references stay confined to documented kernel sources and scheduler metrics.
