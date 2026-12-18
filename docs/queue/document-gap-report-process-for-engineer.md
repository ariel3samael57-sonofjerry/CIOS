# Document Gap Report Process For Engineer

<!-- drafted by the CIOS dev queue (job #6736, model tier large); merged on green CI, reported -->
## Document gap report process for engineering apps in CIOS langs

The process starts when an engineering application written in a CIOS language shows missing coverage in its supporting documentation. The engineer invokes cios-model first to locate the gap and propose the needed addition. On any failure or timeout the request moves to gemini, then groq, then openrouter, and finally the local instance. All work stays inside paper or testnet boundaries with no external network calls that could reach live systems. The resulting report must contain only changes that add executable logic to the target file. Before the change is accepted, the engineer runs the relevant test suite to confirm failure without the update and success after it. The host gate must also pass and the full CI pipeline must finish green. Evidence attached to the report consists of the test output logs and the exact diff that produced the passing state. This sequence closes the loop between application development and documentation without introducing stubs or incomplete sections.

<!-- drafted by the CIOS dev queue (job #12050, model tier large); merged on green CI, reported -->
## Document Gap Report Process for Engineering Apps

Engineering applications in CIOS must follow a structured gap-report process before any change lands. The process begins when an engineer identifies missing or incomplete logic in a target subsystem. A gap report is filed as a markdown document under docs/gaps/ with a descriptive filename. The report must name the target file, describe the missing behavior in plain terms, and specify the acceptance test that will fail without the fix.

The engineer then implements the change using the cios-model toolchain with the fallback chain: gemini, then groq, then openrouter, then local. No mainnet, real wallets, keys, or secrets are used at any stage. The implementation must contain real logic - no stubs, comment-only placeholders, or scaffolding diffs.

Before submission, the engineer runs the acceptance test locally to confirm it fails without the change. The patch is then submitted as a unified diff. CI runs the full test suite including the new acceptance test. The host gate validates the diff applies cleanly and the test passes. Only when CI is green and the host gate passes does the change merge.

Evidence required for merge: the test output showing the failure before and success after, plus the unified diff showing the exact change. Documentation updates accompany the code change if the gap affected user-visible behavior.
