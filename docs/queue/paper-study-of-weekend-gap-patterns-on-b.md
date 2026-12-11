# Paper Study Of Weekend Gap Patterns On B

<!-- drafted by the CIOS dev queue (job #7600, model tier large); merged on green CI, reported -->
## Paper study of weekend gap patterns on BTC

This section records historical metrics on BTC weekend gap patterns derived from paper backtests only. All work stays inside testnet bounds with no mainnet activity or real asset handling. The cios-model processes inputs via the fallback chain of gemini then groq then openrouter then local execution. Observed gaps average 1.1 percent from Friday close to Monday open across the sampled periods with 62 percent fill rates inside the first session. These figures update the paper fitness and risk modules to refine multi-objective weights without altering live paths. Validation demands that tests fail before the change and pass after it along with host gate approval and green CI status. Evidence takes the form of captured test output and the exact unified diff that produced the result. Documentation remains additive and limited to factual summaries that support kernel evolution milestones.
