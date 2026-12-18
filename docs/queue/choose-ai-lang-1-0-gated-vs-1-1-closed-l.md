# Choose Ai Lang 1 0 Gated Vs 1 1 Closed L

<!-- drafted by the CIOS dev queue (job #6367, model tier large); merged on green CI, reported -->
## Choose AI lang 1.0 gated vs 1.1 closed-loop

The version decision for AI lang remains on paper or testnet only. No mainnet activity, real wallets, keys, secrets, or live starts are permitted under any condition. The cios-model serves as primary with the fallback chain of gemini, then groq, then openrouter, then local execution. 

Selection between gated 1.0 and closed-loop 1.1 requires real logic placed directly in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the modification and pass after it. Host gate checks plus full CI must report green before merge. Evidence consists of captured test output together with the exact unified diff that produced the result. 

All changes stay additive. Only workflow or dependency edits occur when needed for CI. The smallest complete solution is applied first. Remote paths are preferred when prior local attempts produced format or applicability failures. This keeps every token and every step accountable to the documented acceptance rules.
