# Run Paper Study Of Overnight Gap Statist

<!-- drafted by the CIOS dev queue (job #12578, model tier large); merged on green CI, reported -->
## Run paper study of overnight gap statistics on ETH/USDT

This document outlines a historical analysis of overnight gap statistics for ETH/USDT using only archived price data. The study runs under paper conditions with no trading execution, no mainnet access, and no wallet or key material involved. All work stays within testnet or offline replay environments.

The workflow begins with cios-model and applies the fallback chain of gemini, then groq, then openrouter, and finally local execution if earlier stages return errors. Input consists of timestamped daily closes and opens drawn from public historical records. Output metrics include gap size distribution, frequency by weekday, and simple volatility ratios computed on the overnight interval.

Implementation adds real logic to the target module so that tests fail without the change. A host gate check and full CI run must both pass before the result is accepted. Evidence consists of captured test output together with the exact unified diff that introduced the logic. The entire effort remains additive and limited to the documented scope.
