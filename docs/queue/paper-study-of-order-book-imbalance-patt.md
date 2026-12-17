# Paper Study Of Order Book Imbalance Patt

<!-- drafted by the CIOS dev queue (job #14952, model tier large); merged on green CI, reported -->
## Paper study of order book imbalance patterns 2026-Q2

This offline historical review examines order book imbalance patterns using only paper data and testnet replay. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The workflow invokes cios-model with the fallback chain gemini then groq then openrouter then local to generate imbalance metrics from historical snapshots. Real logic is placed in the target module so that tests fail without the change and pass after it. Host gate checks plus CI must remain green before any merge. Evidence consists of test output logs together with the exact unified diff that introduces the logic. All steps follow additive drive rules and avoid any overwrite of existing files. The study records only synthetic results suitable for later kernel integration under the documented constraints.
