# Document Ai Lang Type Checker Error Mess

<!-- drafted by the CIOS dev queue (job #7441, model tier large); merged on green CI, reported -->
## Document AI lang type-checker error messages

The AI language type checker produces error messages for paper validation of language constructs in testnet settings. Messages identify type mismatches on declarations, invalid signatures, and scope violations with line numbers and brief descriptions. Primary processing uses the cios-model. When inconclusive, the chain continues to gemini, then groq, then openrouter, and finally local execution. All activity stays within paper or testnet bounds with no external deployments. Tests confirm that malformed inputs trigger the documented messages while valid inputs pass without output. Integration occurs through the kernel shell for offline checks. Host gate verification and CI results establish that changes produce failing tests until the checker logic is present. Evidence consists of run logs showing exact error strings and the minimal diff that adds the required detection paths.

<!-- drafted by the CIOS dev queue (job #13767, model tier large); merged on green CI, reported -->
## Document AI lang type checker error message catalog

The AI language type checker catalog for CIOS version 0.99.0 lists reference messages used during static validation of freestanding C11 sources in the kernel directory. Messages cover type mismatches in pointer handling within memory modules, invalid argument counts in scheduler functions, and regime detection failures in fitness evaluation paths. Each entry notes the originating file line count and expected failure mode under paper-only test conditions. The catalog draws from modules handling call graphs, buffer caches, and network stacks to ensure consistent reporting across arches. Generation relies on cios-model with the specified fallback sequence for reliable output in testnet runs. Real logic enforces checks that surface only when actual type violations exist, supported by failing tests and green CI results. All material stays limited to reference use without live deployment elements.
