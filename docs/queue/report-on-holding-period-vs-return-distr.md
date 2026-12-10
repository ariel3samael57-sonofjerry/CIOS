# Report On Holding Period Vs Return Distr

<!-- drafted by the CIOS dev queue (job #6222, model tier large); merged on green CI, reported -->
## Report on Holding Period versus Return Distributions Kraken Pairs

A paper historical study reviewed holding periods against return distributions on Kraken pairs. All work remained inside testnet and simulated boundaries with no live orders or external accounts. The process applied cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Shorter holding intervals produced wider return spreads while longer intervals narrowed variance around central values. Metrics aligned with existing paper fitness and backtest modules already present in the kernel sources. No secrets, keys, or mainnet elements entered the workflow. Test vectors confirmed the distributions before any documentation update. The resulting observations support further controlled refinement of risk parameters under the same paper-only rules. Evidence consists of repeated simulation runs that match prior kernel test outcomes.
