# Paper Study Of Mean Reversion Speed On M

<!-- drafted by the CIOS dev queue (job #13672, model tier large); merged on green CI, reported -->
## Paper study of mean reversion speed on major pairs

This section records a paper-only examination of mean reversion speed across major currency and equity pairs using historical price series. All work stays within testnet boundaries and draws exclusively from archived datasets. The study employs the cios-model pipeline with the ordered fallback of gemini, groq, openrouter, and local execution to generate regime labels and half-life estimates. Kernel components such as synth_mean_reversion and paper_regime supply the fixed-point arithmetic and walk-forward scaffolding required for repeatable runs. Acceptance requires that the target file contain executable logic rather than comments or placeholders, that unit tests fail in its absence, and that both host gate and CI complete green. Evidence consists of captured test output together with the precise unified diff that introduced the change. The resulting statistics remain strictly historical and carry no implication for live execution.
