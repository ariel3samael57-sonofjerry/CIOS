# Generate Paper Backtest Summary For Ema 

<!-- drafted by the CIOS dev queue (job #5972, model tier large); merged on green CI, reported -->
## Generate paper backtest summary for EMA crossover variants

The request calls for a paper backtest summary covering EMA crossover variants. Work uses only public data and the harness already present in kernel/paper_backtest.c together with related files such as kernel/paper_evolve_fitness.c and kernel/paper_fitness.c. Execution stays strictly on paper or testnet. The cios-model handles the query with the ordered fallback chain of gemini, groq, openrouter, and local. Real implementation logic must reside in the target rather than stubs or comments. Tests are required to fail in the absence of the change. Host gate checks and CI must both report green. Evidence takes the form of captured test output plus the exact unified diff that produces the modification. Development follows recorded practices that favor additive changes, minimal output, and selection of a mid-tier remote when prior attempts have shown timeout patterns. The resulting summary stays within the documented word range and uses only plain ASCII punctuation.
