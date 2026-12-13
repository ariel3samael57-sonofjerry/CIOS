# Draft Gap Report Template For Cios Engin

<!-- drafted by the CIOS dev queue (job #7654, model tier large); merged on green CI, reported -->
## Draft gap report template for CIOS engineering applications

This template standardizes reports on missing language features in the CIOS kernel. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Reports must specify use of the cios-model with the fallback sequence gemini, groq, openrouter, then local. 

Each report opens with a clear gap statement, followed by the exact acceptance criteria. Real logic must appear in the target file. Stubs, comments only, or scaffolding changes are rejected. Tests must fail without the proposed edit and pass after it. The host gate must succeed along with full CI. Evidence consists of the failing test output before the change, the passing output after, and the precise unified diff that produced the result.

Reports close with verification that the change meets the host gate and that no wider prompt is issued until the current test failure is resolved. All text uses plain ASCII punctuation and stays within the required length.

<!-- drafted by the CIOS dev queue (job #9237, model tier large); merged on green CI, reported -->
## Draft gap report template for CIOS engineering apps

This template standardizes closure of missing feature reports for CIOS engineering applications. All work remains on paper or testnet. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Reports begin by naming the target file and the exact missing logic. They specify use of cios-model with the fallback chain gemini, then groq, then openrouter, then local. 

Acceptance requires real logic placed in the target, not stubs, comments, or scaffolding. Tests must fail without the change and pass after it. Host gate checks and CI must both reach green status. Evidence consists of the failing and passing test output plus the unified diff that produced the result. 

Each report lists the precise acceptance tests, the model sequence used, and the measured token count for the minimal successful patch. Reports end with confirmation that the change was the smallest complete solution and that no redundant steps occurred. This format ensures consistent, verifiable closure across all engineering gaps.
