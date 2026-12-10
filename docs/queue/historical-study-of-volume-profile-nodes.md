# Historical Study Of Volume Profile Nodes

<!-- drafted by the CIOS dev queue (job #6322, model tier large); merged on green CI, reported -->
## Historical study of volume profile nodes on ETH/USDT

Paper-only profile analysis examines volume distribution across price levels on ETH/USDT pairs using simulated data feeds. The study processes historical tick records through fixed-point arithmetic routines that compute node density without live market access. All calculations remain confined to test vectors and backtest harnesses inside the kernel tree. 

CIOS invokes cios-model via the ordered fallback chain of gemini, groq, openrouter, and local execution when remote endpoints return timeouts. Each run records fitness scores derived from turnover-adjusted metrics and regime filters. Output consists of node lists that feed into journal logs for later review. 

No execution path initiates real orders, wallet operations, or mainnet connections. Acceptance requires passing host gate checks and CI verification on the generated test vectors. Evidence includes captured run logs that demonstrate logic execution and measurable changes in profile output when the analysis module is present. The approach records 198 prior job outcomes to refine selection of viable paper configurations.
