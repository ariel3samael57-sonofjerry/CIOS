# Paper Study Of Lead Lag Relationships Ac

<!-- drafted by the CIOS dev queue (job #7914, model tier large); merged on green CI, reported -->
## Paper study of lead-lag relationships across Kraken pairs

Historical correlation analysis of lead-lag effects across Kraken trading pairs forms the core of this paper-only study. All work remains confined to testnet data and synthetic replay. The implementation uses cios-model with the required fallback chain of gemini followed by groq, then openrouter, and finally local execution. Real logic resides in the target module rather than stubs or comments. Tests must fail without the added correlation routines and pass only after the change. Host gate verification plus full CI green status serve as final acceptance gates. Evidence consists of captured test output together with the exact unified diff that produced the result. The study draws on existing paper backtest, paper fitness, and paper regime modules already present in the kernel tree. No mainnet access, live orders, or external keys appear at any stage. The resulting document records measured lag values and stability metrics under multiple volatility regimes.
