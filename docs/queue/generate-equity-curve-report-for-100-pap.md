# Generate Equity Curve Report For 100 Pap

<!-- drafted by the CIOS dev queue (job #6844, model tier large); merged on green CI, reported -->
## Generate equity curve report for 100 paper-evolved candidates

The task produces an automated paper-only summary of equity curves for 100 candidates evolved under the existing harness. All steps remain confined to paper or testnet execution. No mainnet activity, real wallets, keys, or live orders occur at any point. The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution when needed. Real logic must reside in the target file rather than stubs or comments. Tests are required to fail in the absence of the change and to pass once applied. Host gate checks and full CI must both report green before acceptance. Evidence consists of captured test output together with the exact unified diff that implements the addition. The resulting document stays between 120 and 300 words, uses only plain ASCII punctuation, and begins with its own level-two heading.
