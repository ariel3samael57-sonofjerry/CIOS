# Paper Study Of Funding Rate Regime Shift

<!-- drafted by the CIOS dev queue (job #9206, model tier large); merged on green CI, reported -->
## Paper study of funding rate regime shifts on ETH

This offline study examines public historical funding rate series for ETH perpetuals using only archived records. Analysis runs entirely within the kernel paper modules for regime detection and walk-forward evaluation. The cios-model executes under the ordered fallback of gemini then groq then openrouter then local. All steps stay inside test vectors and documented fitness functions without external live feeds. Core logic for shift identification and stability scoring is placed directly in the target file so that tests fail if the computation is removed. Host gate verification plus full CI passage supply the acceptance evidence through recorded outputs and the applied change. Results stay limited to paper metrics and internal logs. No paths reach mainnet endpoints or any credential material.
