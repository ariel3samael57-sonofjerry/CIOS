# Document Seal Package Format For Hosted 

<!-- drafted by the CIOS dev queue (job #5933, model tier large); merged on green CI, reported -->
## Document SEAL package format for hosted stdlib modules

The SEAL package format provides a minimal container for hosting standard library modules inside the CIOS kernel. Packages begin with a manifest header that lists module names sizes and load addresses followed by bytecode sections and a short metadata trailer. Hosted modules are resolved through the virtual file system after the kernel performs basic integrity checks. Research work stays restricted to paper and testnet use with the required fallback chain of cios-model then gemini groq openrouter and local execution. Real logic must reside in the target module so that tests fail without the change and pass after it. Acceptance depends on host gate approval plus green continuous integration results supported by captured test output and the exact unified diff. All steps follow additive drive rules and avoid any mainnet activity or external keys.
