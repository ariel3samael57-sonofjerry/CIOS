# Paper Study Of Slippage By Trade Size On

<!-- drafted by the CIOS dev queue (job #14530, model tier large); merged on green CI, reported -->
## Paper study of slippage by trade size on simulated 1m bars

This offline report examines slippage measured across trade sizes on simulated one-minute bars. All work stays inside paper and testnet bounds with no mainnet access, real wallets, keys, or live orders. The analysis runs through cios-model using the ordered fallback of gemini, then groq, then openrouter, and local execution when needed. Real logic for slippage estimation by size is placed in the target module so that tests fail without the change. Host gate checks and full CI runs reach green status before acceptance. Evidence consists of test output showing the expected failure mode before the update and the passing results after, together with the exact diff that introduced the logic. The study records average slippage, variance, and size thresholds observed on the simulated bars. Results remain reproducible from the provided test vectors and require no external data sources.
