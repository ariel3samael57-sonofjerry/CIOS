# Document Ai Lang Type Checker Error Mess

<!-- drafted by the CIOS dev queue (job #7441, model tier large); merged on green CI, reported -->
## Document AI lang type-checker error messages

The AI language type checker produces error messages for paper validation of language constructs in testnet settings. Messages identify type mismatches on declarations, invalid signatures, and scope violations with line numbers and brief descriptions. Primary processing uses the cios-model. When inconclusive, the chain continues to gemini, then groq, then openrouter, and finally local execution. All activity stays within paper or testnet bounds with no external deployments. Tests confirm that malformed inputs trigger the documented messages while valid inputs pass without output. Integration occurs through the kernel shell for offline checks. Host gate verification and CI results establish that changes produce failing tests until the checker logic is present. Evidence consists of run logs showing exact error strings and the minimal diff that adds the required detection paths.
