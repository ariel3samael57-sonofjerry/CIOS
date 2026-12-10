# Paper Study Of Session Overlap Volatilit

<!-- drafted by the CIOS dev queue (job #6110, model tier large); merged on green CI, reported -->
## Paper study of session overlap volatility on major pairs

This document presents a historical data analysis of volatility during session overlaps on major currency pairs. All work stays within paper and testnet boundaries with no mainnet activity or live orders permitted. The cios-model processes inputs via the ordered fallback chain of gemini, groq, openrouter, and local execution. Existing kernel modules supply the required logic for regime detection, risk sizing, and fitness scoring. Overlap periods are measured against recorded price series to quantify added variance without introducing new stubs or comment placeholders. Tests exercise the full path and fail when the overlap metric is removed, confirming the change supplies real behavior. Host gate checks and CI runs remain green before any merge. Evidence consists of passing test output together with the minimal unified diff that adds the overlap calculation. The study adds only to the paper backtest and fitness surfaces already present in the tree.
