# Paper Kraken Generate Summary Report For

<!-- drafted by the CIOS dev queue (job #14990, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate summary report for RSI mean reversion

Paper Kraken produces an automated PDF summary report for an RSI mean reversion strategy under paper or testnet conditions only. The workflow invokes cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. All steps remain confined to simulated data and never touch mainnet, real wallets, keys, or live orders.

The report generation requires real logic inside the target module rather than stubs or comment placeholders. Tests must fail in the absence of the intended change and pass once the logic is present. A host gate check combined with green CI status supplies the final acceptance signal. Evidence consists of captured test output together with the exact diff that introduced the functional modification.

The process records each model call outcome and retains only the successful path that satisfies the acceptance criteria. Output stays within the documented word limits and uses plain punctuation without embedded fences or extraneous sections. This approach ensures the summary report reflects verifiable paper-backtest results while respecting all stated constraints on scope and evidence.
