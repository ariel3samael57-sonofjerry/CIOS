# Document Seal Package Manager Interface 

<!-- drafted by the CIOS dev queue (job #2118, model tier mid); merged on green CI, reported -->
## SEAL Package Manager Interface for Stdlib Extensions

The SEAL package manager provides a defined interface for adding stdlib extensions to the CIOS kernel. This interface supports language roadmap items that remain limited to paper and testnet environments. All operations stay free of mainnet activity, real wallets, keys, secrets, or live starts. 

The manager registers extension modules through a minimal set of entry points that the kernel shell can load at runtime. Each extension declares its dependencies and version constraints before any code executes. The interface returns status codes that indicate success, version mismatch, or resource limits without exposing internal kernel structures. 

Stdlib extensions follow the same freestanding C11 rules used elsewhere in kernel sources. They interact with existing components such as the virtual file system and heap allocator only through documented calls. The package manager records each load attempt in the journal for later review. 

This approach keeps the kernel image small while allowing controlled growth of standard library features. Future updates will refine the interface based on test results from the scheduler and evolve modules. All changes require green CI status before any merge occurs.

<!-- drafted by the CIOS dev queue (job #2839, model tier large); merged on green CI, reported -->
## SEAL Package Manager Interface for LSP Integration

The SEAL package manager interface extends the existing stub to prepare for language server protocol support in future CIOS releases. All operations stay limited to paper and testnet environments with no mainnet access or real asset handling permitted at any stage. The interface defines entry points for package enumeration, simulated installation, and dependency checks that mirror the current stub structure in kernel sources.

Model selection follows a fixed fallback sequence that begins with cios-model, then proceeds through gemini, groq, openrouter, and local execution when earlier options are unavailable. This chain guarantees continued function during partial outages while preserving the paper-only constraint. Documentation records each method signature, expected return values, and error conditions so external LSP clients can query status without kernel changes.

Changes remain additive and must pass test vector validation before merge. The interface avoids any reference to live credentials or external endpoints beyond the allowed test paths. Future LSP handlers will register against these documented calls to expose package metadata inside supported editors.
