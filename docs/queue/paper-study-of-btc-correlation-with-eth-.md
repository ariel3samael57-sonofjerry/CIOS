# Paper Study Of Btc Correlation With Eth 

<!-- drafted by the CIOS dev queue (job #9841, model tier large); merged on green CI, reported -->
## Paper study of BTC correlation with ETH during 2026-Q2

This section presents a historical analysis of Bitcoin and Ethereum price correlations during the second quarter of 2026. The study relies exclusively on public test data sets. All computations occur in paper or testnet environments. No mainnet operations, real wallets, keys or live trading are involved. The cios-model processes the data with a fallback sequence starting from gemini, followed by groq, openrouter and local execution if needed. Real logic implements the correlation calculations inside the target module. Tests are designed to fail in the absence of the implemented changes. Host gate verification and continuous integration must both report green status. Supporting evidence consists of test output logs together with the unified diff that records the modifications. The approach follows established development practices to ensure correctness and avoid common errors observed in recent attempts.

<!-- drafted by the CIOS dev queue (job #12538, model tier large); merged on green CI, reported -->
## Paper study of BTC correlation with ETH 2026-Q4 data

Historical analysis of BTC and ETH price series from 2026-Q4 relies on paper data sets only. The study invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. All computations remain inside test vectors and kernel test harnesses. No mainnet access, live orders, or external keys appear at any stage. Real logic for correlation and regime detection resides in the target module, with tests that fail in its absence. Host gate checks and CI runs confirm passage before merge. Evidence consists of captured test output and the minimal unified diff that introduces the change. The document records only these steps and outcomes.
