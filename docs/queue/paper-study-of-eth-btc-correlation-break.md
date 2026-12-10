# Paper Study Of Eth Btc Correlation Break

<!-- drafted by the CIOS dev queue (job #6467, model tier large); merged on green CI, reported -->
## Paper study of ETH/BTC correlation breakdown events

This paper-only study examines ETH/BTC correlation breakdown events drawn from krakenbot history logs. All analysis occurs inside testnet and simulated environments with no mainnet access, real wallets, keys, or live orders permitted at any stage. The cios-model handles processing through the fallback chain of gemini then groq then openrouter and finally local execution to maintain continuity. Rolling correlation windows and regime indicators identify periods of abrupt decoupling between the two assets. Detected events feed into existing paper fitness and evolve modules for weight refinement under multi-objective criteria. Validation demands host gate approval plus green CI results supported by test output evidence. The work stays additive to the documentation tree and avoids any scaffolding or stub logic. Outcomes remain repeatable through fixed random seeds and portable frame allocation paths already present in the kernel.
