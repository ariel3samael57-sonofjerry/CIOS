# Ai Lang Document Testnet Deployment Chec

<!-- drafted by the CIOS dev queue (job #12700, model tier large); merged on green CI, reported -->
## AI lang: Document testnet deployment checklist for contracts

Testnet deployment for AI lang contracts follows a strict paper-only workflow. All activity stays on testnet or simulated environments. No mainnet access, real wallets, keys, secrets, or live orders are permitted at any stage. The process begins with cios-model using the fallback chain of gemini, then groq, then openrouter, then local execution when prior options are unavailable.

A valid deployment requires real logic present in the target contract. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the proposed change and pass after it. The host gate must report success and CI must remain green. Evidence consists of captured test output plus the exact diff that produced the result.

Each step records the model used, the test command, and the outcome. Only changes that meet the acceptance rules advance. The checklist enforces additive updates and avoids any overwrite of existing files. Deployment halts if any gate reports failure or if evidence is incomplete. This sequence ensures reproducible, verifiable testnet results without external dependencies.
