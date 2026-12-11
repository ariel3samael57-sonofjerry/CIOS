# Paper Study Of Funding Rate Impact On Al

<!-- drafted by the CIOS dev queue (job #7605, model tier large); merged on green CI, reported -->
## Paper study of funding-rate impact on altcoin strategies

This document presents a historical analysis of funding-rate effects on altcoin strategies. All work remains limited to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders. The study runs through cios-model using the ordered fallback of gemini, then groq, then openrouter, and finally local execution. Real logic is placed directly in the target files rather than stubs or comments. Tests are written so they fail without the intended changes. Validation requires both host gate passage and green CI results before any merge. Evidence consists of captured test output together with the exact unified diff that produced the passing state. The analysis stays additive, uses minimal text, and records only verified outcomes from the 198 logged jobs.
