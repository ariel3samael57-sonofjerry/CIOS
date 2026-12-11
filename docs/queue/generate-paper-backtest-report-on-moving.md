# Generate Paper Backtest Report On Moving

<!-- drafted by the CIOS dev queue (job #7612, model tier large); merged on green CI, reported -->
## Generate paper backtest report on moving average crossover variants

This task produces a paper-only backtest report that compares moving average crossover variants inside the CIOS kernel. All work stays on test vectors and simulated data. No mainnet access, live orders, or external keys are used at any stage. The report generation invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution when earlier providers are unavailable. 

Implementation places executable logic directly in the target file rather than comments or placeholders. Existing tests must fail before the change and pass after it. The host gate runs on every iteration and blocks further work until all checks report green. Evidence consists of captured test output together with the exact unified diff that produced the passing state. 

The document records only the minimal steps required to reach a complete, verifiable report. Changes remain additive and respect the current scheduler scores for test_vectors and related milestones.
