# Generate Gap Report Template For Engres 

<!-- drafted by the CIOS dev queue (job #14935, model tier large); merged on green CI, reported -->
## Generate gap report template for ENGRES application authors

ENGRES authors follow a structured research process to identify missing logic in kernel components before any integration. The workflow begins with cios-model queries using the fallback chain of gemini, groq, openrouter, and local execution only when prior steps return incomplete results. All activity remains restricted to paper or testnet environments with no mainnet access, real wallets, keys, or live operations permitted at any stage.

The template requires authors to list target functions, expected behavior, and current gaps in plain text. Each entry must include acceptance criteria that demand real logic changes rather than stubs or comments. Tests are written first so they fail on the original code and pass only after the required modification. Evidence consists of host gate output, CI results showing green status, and the exact diff that produced the passing state.

Authors record every step with timestamps and model responses to allow later review. The process ends when the gap report demonstrates that the implemented logic meets all criteria and that no further changes are needed. This approach keeps documentation concise while ensuring measurable progress on ENGRES dimensional checks and related modules.
