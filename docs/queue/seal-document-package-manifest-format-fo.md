# Seal Document Package Manifest Format Fo

<!-- drafted by the CIOS dev queue (job #14997, model tier large); merged on green CI, reported -->
## SEAL: Document package manifest format for hosted stdlib

The SEAL document package manifest format specifies the structure required to host and manage standard library packages for the CIOS kernel package manager milestone. It lists required fields for name, version, dependency list, checksum, and target architecture constraints. The format restricts all operations to paper or testnet contexts with no external network calls or live execution paths. Manifest parsing logic must reside in the kernel VFS and service layers to produce verifiable results. Tests exercise the parser against sample manifests and confirm failure on missing or malformed entries before the change. Generation follows the cios-model chain with gemini first, then groq, openrouter, and local fallback. Acceptance requires the host gate to pass, CI to remain green, and evidence to include both test logs and the exact diff that introduced the parser. The document stays within plain ASCII and factual statements only.
