# Paper Kraken Drawdown Penalty Weighting 

<!-- drafted by the CIOS dev queue (job #11000, model tier large); merged on green CI, reported -->
## Paper Kraken: Drawdown penalty weighting study

Paper Kraken drawdown penalty weighting forms a core part of the paper-only fitness analysis pipeline. The study examines how maximum drawdown values interact with profit factor and other metrics to produce stable scores under simulated market regimes. All calculations remain confined to test vectors and historical replay data. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

Weighting adjustments apply a linear penalty scaled by drawdown depth and duration. This approach reduces over-optimism in high-volatility windows while preserving sensitivity to consistent equity curves. Multiple fitness modules contribute inputs, including drawdown extraction, regime filters, and partial-fill simulators. Each component runs in isolation before aggregation.

Validation requires that tests fail when the weighting logic is removed or replaced by stubs. Host gate checks and continuous integration must both report green before any merge. Evidence consists of the exact test output logs together with the minimal unified diff that introduces the change. The process follows the established fallback chain for model selection and adheres to additive-only documentation rules. Results are recorded for later scheduler scoring.
