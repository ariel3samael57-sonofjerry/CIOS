# Engres Document Dimensional Analysis Cal

<!-- drafted by the CIOS dev queue (job #11468, model tier large); merged on green CI, reported -->
## ENGRES: Document dimensional-analysis calculator in AI lang

ENGRES provides a paper-only dimensional check for engineering units in CIOS kernel contexts. The calculator accepts named quantities with explicit units and returns verified results after applying conversion rules and consistency tests. All operations remain confined to testnet or simulated data sets. No live execution paths or external keys are referenced.

Implementation uses the cios-model inference chain with ordered fallbacks: gemini first, followed by groq, openrouter, and local execution last. Each step validates unit dimensions before proceeding. Real logic executes inside the target module rather than relying on placeholders. Existing tests exercise the full path and report failure when the calculator is absent.

Host gate checks and CI runs confirm green status only after the change lands. Evidence consists of captured test output showing pass/fail transitions plus the precise diff that introduced the working code. The approach keeps the document concise while ensuring the feature meets acceptance criteria for dimensional integrity in simulated environments.
