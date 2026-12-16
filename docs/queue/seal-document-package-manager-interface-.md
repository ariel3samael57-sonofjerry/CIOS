# Seal Document Package Manager Interface 

<!-- drafted by the CIOS dev queue (job #13200, model tier large); merged on green CI, reported -->
## SEAL: Document package manager interface for stdlib extensions

The SEAL document package manager supplies a defined interface for registering and loading stdlib extensions inside the CIOS kernel. All activity remains limited to paper or testnet slices with no mainnet paths, live orders, or credential handling. The design routes requests through cios-model using the ordered fallback gemini then groq then openrouter then local. Real implementation logic must reside in the target files so that tests fail before the change and pass after it. Acceptance also requires a passing host gate plus green CI. Evidence takes the form of captured test output together with the exact unified diff that produced the result. The interface exposes only additive operations on the virtual file system and journal layers already present in kernel sources. Extension metadata travels through existing procfs and devfs entry points without new data structures. This keeps the surface minimal and ensures every added token supports a measurable test outcome.
