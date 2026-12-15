# Document Boot Sequence For M0 Milestone 

<!-- drafted by the CIOS dev queue (job #12922, model tier large); merged on green CI, reported -->
## Document boot sequence for M0 milestone in Skynet

The M0 milestone centers on documenting the kernel boot sequence inside the Skynet test environment. All activity stays restricted to paper or testnet conditions with no mainnet access, real wallets, keys, or live orders permitted at any stage. The documented sequence begins with early memory mapping and proceeds through processor identification, interrupt setup, and device initialization while remaining fully freestanding. Cios-model drives the generation task through its defined fallback chain of gemini, then groq, then openrouter, and finally local execution. Acceptance criteria require actual functional logic in the target rather than comment placeholders or scaffolding. Tests must fail without the change, and both host gate and continuous integration must report green status. Evidence takes the form of captured test output together with the exact diff that produced the result. Changes remain additive and respect established load limits.
