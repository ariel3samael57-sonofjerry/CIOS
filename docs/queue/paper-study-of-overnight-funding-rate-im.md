# Paper Study Of Overnight Funding Rate Im

<!-- drafted by the CIOS dev queue (job #6972, model tier large); merged on green CI, reported -->
## Paper study of overnight funding-rate impact on perps

Archived data supplies the complete input set for measuring overnight funding rate effects on perpetual contract performance. All work occurs inside paper and testnet boundaries with no mainnet access, wallets, keys, or live orders permitted. The cios-model executes through the defined fallback order of gemini, groq, openrouter, and local resources when earlier stages are unavailable. Functional logic resides in the target module rather than comments or placeholders. Tests are constructed to fail before the change and pass after it. Host gate review together with green CI results establish acceptance. Evidence consists of captured test output and the exact unified diff that introduces the required behavior. Changes remain additive, minimal, and limited to documented kernel sources.
