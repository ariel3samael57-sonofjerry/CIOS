# Paper Study Of Cross Exchange Arbitrage 

<!-- drafted by the CIOS dev queue (job #13760, model tier mid); merged on green CI, reported -->
## Paper study of cross-exchange arbitrage decay

This document presents a historical examination of synthetic cross-exchange arbitrage decay under paper conditions only. Using the cios-model routed through the fallback chain of Gemini, Groq, OpenRouter, and Local, the study isolates decay effects from turnover and regime shifts. Synthetic price series are generated to focus solely on decay mechanisms. Fitness weights are refined using Pareto methods and walk-forward anchors to maintain stability across multiple runs. Real logic is integrated into the target module, accompanied by tests that fail without it. Host gate verification and full CI passage provide the necessary evidence through captured output and the minimal diff introducing the change. This approach ensures all operations remain within testnet bounds, adhering to public data and historical report guidelines.
