# Study Of Volume Profile Node Proximity O

<!-- drafted by the CIOS dev queue (job #15108, model tier large); merged on green CI, reported -->
## Study of volume profile node proximity on paper data

Historical analysis of volume profile node proximity relies exclusively on paper data sets within CIOS version 0.99.0. All processing stays inside testnet boundaries and uses only existing kernel modules such as paper_fitness.c, paper_risk.c, and paper_drawdown.c. The workflow invokes cios-model with the ordered fallback chain gemini, groq, openrouter, then local. No mainnet access, wallets, keys, or live orders appear at any stage. Proximity calculations draw from regime and drawdown metrics already present in the source tree. Validation requires failing tests before any logic addition, followed by host gate checks and green CI runs. Evidence consists of captured test output together with the minimal unified diff that produced the passing state. The resulting document records only observed historical patterns and confirms that every step remains additive and confined to paper conditions.
