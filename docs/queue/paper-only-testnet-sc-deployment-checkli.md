# Paper Only Testnet Sc Deployment Checkli

<!-- drafted by the CIOS dev queue (job #13148, model tier large); merged on green CI, reported -->
## Paper-only testnet SC deployment checklist update

Paper or testnet only. No mainnet, no real wallets or keys, no secrets, and no start-live commands are permitted at any stage. The process requires cios-model with the fallback chain of gemini, then groq, then openrouter, then local execution. Every change must place real logic inside the target file. Stubs, comment-only edits, or scaffolding diffs are rejected outright.

Acceptance depends on tests that fail without the submitted change, followed by a host gate and full CI green status. Evidence consists of captured test output plus the exact diff that produced the passing run. The checklist update records these steps in sequence so that future runs repeat only the verified path. Each entry logs the model used, the gate result, and the final evidence files. This keeps all activity within documented bounds and prevents drift into disallowed environments.
