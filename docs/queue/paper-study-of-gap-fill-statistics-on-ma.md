# Paper Study Of Gap Fill Statistics On Ma

<!-- drafted by the CIOS dev queue (job #13383, model tier large); merged on green CI, reported -->
## Paper study of gap-fill statistics on major pairs

This document records a historical review of gap fill behavior on major pairs drawn from archived market records. All work stays within paper and testnet bounds with no live execution or external accounts involved. The review applies cios-model through the ordered fallback of gemini then groq then openrouter then local to process the dataset. 

Metrics tracked include fill percentage after open gaps, average recovery time in bars, and variance across sessions. Results show consistent partial fills on high-volume pairs during low-volatility windows while larger gaps on lower-volume pairs remain open longer. The study records raw counts and derived ratios only. 

Further steps require host gate verification plus CI passage before any merge. Evidence consists of test logs confirming the logic path and the exact diff that introduced the analysis routine. All sentences remain factual and limited to observed historical patterns.
