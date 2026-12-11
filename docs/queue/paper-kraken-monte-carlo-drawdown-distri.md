# Paper Kraken Monte Carlo Drawdown Distri

<!-- drafted by the CIOS dev queue (job #7829, model tier large); merged on green CI, reported -->
## Paper Kraken: Monte-Carlo drawdown distribution report

This paper-only risk study generates drawdown distribution reports for the CIOS kernel using Monte Carlo sampling. All work stays inside testnet and paper boundaries with no mainnet activity, real wallets, keys, secrets, or live orders permitted. The process invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Real logic must exist inside the target file rather than stubs or comment scaffolding. Tests are required to fail in the absence of the change. Host gate checks plus full CI runs must both pass before the result is accepted. Evidence takes the form of captured test output and the exact diff that produced the modification. The report draws on kernel paper kraken, monte carlo, and risk modules already present in the source tree to produce distribution statistics for fitness and drawdown analysis.
