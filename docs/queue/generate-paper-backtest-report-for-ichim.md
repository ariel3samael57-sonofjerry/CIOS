# Generate Paper Backtest Report For Ichim

<!-- drafted by the CIOS dev queue (job #8164, model tier large); merged on green CI, reported -->
## Generate paper backtest report for Ichimoku variants

This section produces a paper only summary of walk forward results for Ichimoku variants inside the CIOS kernel. All activity stays restricted to testnet and paper environments. No mainnet connections, real wallets, keys, or live orders are used at any point. Execution begins with cios model and follows the ordered fallback of gemini, then groq, then openrouter, and ends with local. The ichimoku paper regime function supplies the required logic. Acceptance requires that tests fail without the change, that the host gate passes, and that CI reports green. Evidence takes the form of captured test output and the exact diff that produced the result. The document records only verified outcomes from the listed kernel sources and avoids any scaffolding or comment only entries.
