# Study Of Weekend Vs Intraday Volatility 

<!-- drafted by the CIOS dev queue (job #3625, model tier large); merged on green CI, reported -->
## Study of weekend vs intraday volatility clustering on ETH/USDT paper data

This section examines historical volatility patterns in ETH/USDT pairs drawn exclusively from paper datasets. Analysis focuses on clustering effects that differ between weekend periods and standard intraday sessions. All computations remain within test environments using archived records only. The workflow invokes cios-model first, with sequential fallback to gemini, groq, openrouter, and local execution if prior stages return incomplete results. Metrics track realized variance ratios, autocorrelation decay, and regime persistence across defined time windows. Results feed into downstream risk models without any live order routing or external account access. Output files append to the queue directory under additive rules. Validation confirms no mainnet references or credential exposure appear in generated summaries. The study supports later milestone checks for robustness on synthetic series.
