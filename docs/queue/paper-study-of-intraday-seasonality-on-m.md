# Paper Study Of Intraday Seasonality On M

<!-- drafted by the CIOS dev queue (job #13001, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on major pairs

This offline analysis examines intraday seasonality patterns across major currency and asset pairs using only historical datasets. All work remains confined to paper or testnet environments with no mainnet access, real wallets, keys, or live orders permitted at any stage. The study employs the cios-model pipeline with an explicit fallback chain of gemini followed by groq, then openrouter, and finally a local instance to ensure continuity when remote endpoints are unavailable.

Implementation centers on real logic additions inside the target modules rather than stubs or comment placeholders. New functions perform direct time-of-day aggregation and statistical tests on return series, with accompanying unit tests that fail in the absence of the changes. Host gate checks and full CI runs must complete green before any merge. Evidence consists of captured test output logs together with the precise unified diff that introduces the required logic.

The resulting document records observed seasonal effects, risk metrics, and regime filters derived solely from replayed data. All steps follow additive drive rules and avoid any overwrite of existing files.
