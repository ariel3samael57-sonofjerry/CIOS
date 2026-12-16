# Generate Paper Report On Correlation Bet

<!-- drafted by the CIOS dev queue (job #13285, model tier large); merged on green CI, reported -->
## Generate paper report on correlation between volume and volatility

This section describes generation of a paper historical report on correlation between trading volume and volatility. All work remains limited to paper or testnet data. No mainnet activity, wallets, keys or live orders are involved at any stage.

The process begins by invoking cios-model with the fallback chain gemini, then groq, then openrouter, then local. The model ingests only historical paper datasets from kernel/paper_* modules and computes rolling correlation statistics. Real logic is placed in the target file rather than stubs or comments.

A host gate check and CI run are required before merge. Tests must fail without the added logic and pass after the change. Evidence consists of captured test output plus the exact unified diff that produced the result. The report file is written under docs/queue/ and remains additive only. All steps follow the recorded success pattern for test_vectors jobs.
