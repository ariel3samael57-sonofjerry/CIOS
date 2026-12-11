# Draft Gap Report Template For Cios Engin

<!-- drafted by the CIOS dev queue (job #7654, model tier large); merged on green CI, reported -->
## Draft gap report template for CIOS engineering applications

This template standardizes reports on missing language features in the CIOS kernel. All work remains limited to paper or testnet environments. No mainnet activity, real wallets, keys, secrets, or live starts are permitted. Reports must specify use of the cios-model with the fallback sequence gemini, groq, openrouter, then local. 

Each report opens with a clear gap statement, followed by the exact acceptance criteria. Real logic must appear in the target file. Stubs, comments only, or scaffolding changes are rejected. Tests must fail without the proposed edit and pass after it. The host gate must succeed along with full CI. Evidence consists of the failing test output before the change, the passing output after, and the precise unified diff that produced the result.

Reports close with verification that the change meets the host gate and that no wider prompt is issued until the current test failure is resolved. All text uses plain ASCII punctuation and stays within the required length.
