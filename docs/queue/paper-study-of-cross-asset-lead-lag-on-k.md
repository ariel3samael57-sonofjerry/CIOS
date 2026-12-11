# Paper Study Of Cross Asset Lead Lag On K

<!-- drafted by the CIOS dev queue (job #7284, model tier large); merged on green CI, reported -->
## Paper study of cross-asset lead-lag on Kraken

This paper-only correlation report examines lead-lag relationships across assets on Kraken within simulated testnet conditions. All processing stays inside paper environments with no mainnet access, real wallets, keys or live orders. The workflow invokes cios-model via the ordered fallback chain of gemini, groq, openrouter and local execution. Correlation logic resides fully in the target module so that tests fail without the addition. Host gate verification plus CI results must both pass before the change is accepted. Supporting evidence includes captured test output and the exact diff that supplies the required behavior. The report records only those outcomes that satisfy the documented acceptance criteria for paper studies.
