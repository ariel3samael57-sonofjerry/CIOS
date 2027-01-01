# Add Package Manifest Example To Seal Std

<!-- drafted by the CIOS dev queue (job #7664, model tier mid); merged on green CI, reported -->
## Add package manifest example to SEAL stdlib

The SEAL standard library requires a concrete package manifest example to demonstrate the hosted package manager workflow. This document describes the addition of a minimal, self-contained manifest that exercises the resolver, fetcher, and verifier without any live network calls. The example targets paper and testnet environments only; it contains no mainnet addresses, private keys, or secrets, and it does not invoke start-live pathways.

The manifest references a synthetic package named `seal-example-counter` with a single WASM module and a deterministic content hash. The resolver uses the cios-model backend with a configured fallback chain: gemini, then groq, then openrouter, then local. Each backend is invoked with a short timeout; on timeout the chain advances to the next remote rather than extending the call. The fetcher reads the module from a local fixture directory, and the verifier checks the hash against the manifest entry.

Acceptance criteria require real logic in the target files - no stubs, comment-only scaffolding, or placeholder returns. Unit tests for the resolver, fetcher, and verifier must fail before the change and pass after it. The host gate and CI pipeline must report green. Evidence consists of the test output showing the before/after failure-to-success transition and the unified diff that introduces the manifest fixture, the resolver integration, and the test assertions.
