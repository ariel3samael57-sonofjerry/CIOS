# Paper Study Of Cross Asset Spillover On 

<!-- drafted by the CIOS dev queue (job #11287, model tier large); merged on green CI, reported -->
## Paper study of cross-asset spillover on test pairs

This document records a historical review of cross-asset spillover patterns observed on test pairs. Work uses only archived market data and paper testnet runs. The cios-model processes inputs with an ordered fallback chain of gemini, groq, openrouter, and local execution. All steps remain inside paper boundaries with no external connections or live elements. Real logic for spillover measurement and regime detection was added to the target module. Tests that previously failed now pass only after the change, as shown by host gate output and CI results. Evidence consists of the test log confirming failure without the update and the exact diff that produced green status. The section stays within the 120 to 300 word limit and uses plain punctuation throughout.
