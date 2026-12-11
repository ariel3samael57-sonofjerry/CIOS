# Draft Engineering Research Gap Report Te

<!-- drafted by the CIOS dev queue (job #7483, model tier large); merged on green CI, reported -->
## Draft engineering research gap report template usage guide

The template supports identification of engineering gaps in CIOS kernel components such as scheduling, memory management, and driver interfaces. Begin by loading the template through the cios-model interface with the specified fallback sequence of gemini, groq, openrouter, and local execution. Restrict all analysis and examples to paper or testnet contexts without reference to live systems.

Populate each section with concrete observations drawn from source files and test results. Record gaps only when accompanied by failing tests that demonstrate the absence of required logic. Confirm completion through host gate verification and full CI passage before finalizing entries. Attach test output logs and the exact diff that resolves the identified gap as supporting evidence.

Limit document length to essential statements that describe the gap, its location in the kernel tree, and the minimal conditions for closure. Update the report iteratively after each verified test cycle. This process maintains traceability from observation to validated change across all kernel modules.
