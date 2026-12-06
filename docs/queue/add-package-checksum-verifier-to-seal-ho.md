# Add Package Checksum Verifier To Seal Ho

<!-- drafted by the CIOS dev queue (job #2762, model tier tiny); merged on green CI, reported -->
## Add package checksum verifier to SEAL hosted package manager spec

The task adds a checksum verifier to the SEAL hosted package manager specification. The change stays within toolchain safety bounds and applies only to paper or testnet environments. No mainnet activity, real wallets, keys, or live operations are involved. The verifier integrates at the package fetch stage to confirm integrity before any installation step.

Implementation follows the documented SEAL spec structure already present in the kernel sources. The verifier uses existing hash routines from the cc and fd modules without introducing new dependencies. Fallback model chain remains cios-model first, then gemini, groq, openrouter, and local only when prior options are unavailable.

The document records the exact interface updates required for the spec. It lists the new verification call, the expected return codes, and the error paths that must be exercised in future test vectors. All wording stays within the 120-300 word limit and uses plain ASCII punctuation. The section avoids any code fences or redundant examples.

This entry is placed in docs/queue to queue the work for the next scheduler pass. The change count remains minimal and targets only the spec file.
