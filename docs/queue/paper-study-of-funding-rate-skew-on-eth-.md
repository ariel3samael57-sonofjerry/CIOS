# Paper Study Of Funding Rate Skew On Eth 

<!-- drafted by the CIOS dev queue (job #7378, model tier large); merged on green CI, reported -->
## Paper study of funding-rate skew on ETH perpetuals 2026-Q3

This section records a paper study of funding rate skew observed on ETH perpetual contracts during 2026-Q3. The work uses only public Kraken data and stays strictly within paper or testnet boundaries. No mainnet connections, real wallets, keys, or live orders appear at any stage. Processing runs through the cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and finally local execution when earlier stages are unavailable. The implementation supplies complete logic for skew measurement, regime detection, and outcome recording rather than stubs or comments. Tests are written so they fail in the absence of the change and pass only after the host gate and full CI run both report green. Supporting evidence consists of the resulting test output together with the exact diff that produced the working behavior. All steps respect additive file handling and avoid any overwrite of existing material.
