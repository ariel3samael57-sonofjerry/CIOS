# Generate 2026 Q4 Volatility Clustering H

<!-- drafted by the CIOS dev queue (job #14920, model tier large); merged on green CI, reported -->
## Generate 2026-Q4 volatility clustering heatmaps for paper fitness tuning

The section documents a paper-only workflow that produces volatility clustering heatmaps to support fitness tuning inside CIOS. Execution stays restricted to paper or testnet contexts with no mainnet access permitted at any stage. The process invokes cios-model through an ordered fallback of gemini, groq, openrouter, and local execution when prior options are unavailable. Implementation places functional logic directly in the target module so that tests fail before the change and pass after it. Host gate verification plus full CI runs must both complete with green results. Evidence consists of captured test output and the exact diff that introduced the working code. All steps follow additive documentation rules and avoid any reference to live credentials or external trading systems. The resulting file remains concise while recording the required acceptance criteria and fallback order.
