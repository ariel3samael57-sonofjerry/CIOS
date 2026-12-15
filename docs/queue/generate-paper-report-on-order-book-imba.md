# Generate Paper Report On Order Book Imba

<!-- drafted by the CIOS dev queue (job #11875, model tier large); merged on green CI, reported -->
## Generate paper report on order-book imbalance signals

This document describes the process for producing paper reports on order-book imbalance signals. All activity remains a historical study only and is restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live orders are allowed at any stage.

Reports rely on cios-model invoked through the fallback chain gemini, then groq, then openrouter, and finally local. The target must contain real logic rather than stubs, comments, or scaffolding. Tests are required to fail before the change is applied. Host gate checks and CI must both reach green status. Evidence consists of captured test output together with the exact diff that produced the passing result.

The workflow stays additive. Only files listed in the source tree are referenced. Every sentence is kept factual and within the 120-to-300-word limit using plain ASCII punctuation.
