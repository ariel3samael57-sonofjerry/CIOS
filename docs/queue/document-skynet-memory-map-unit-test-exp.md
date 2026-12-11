# Document Skynet Memory Map Unit Test Exp

<!-- drafted by the CIOS dev queue (job #7311, model tier large); merged on green CI, reported -->
## Document Skynet memory-map unit-test expectations

Skynet memory-map unit tests must verify correct parsing of Multiboot2 structures supplied by the existing boot_memory_map_parser. Tests exercise tag iteration starting at offset eight with size recorded at offset zero. Expected outcomes include accurate extraction of memory regions without altering parser logic or introducing new entry points. All validation occurs under paper or testnet conditions only. Model selection follows the ordered fallback of cios-model then gemini then groq then openrouter then local. Acceptance requires executable logic inside the target module, test cases that fail in its absence, and passage through host gate plus CI. Evidence consists of captured test output paired with the minimal diff that enables those results. Changes remain additive and respect load limits on the target platform.
