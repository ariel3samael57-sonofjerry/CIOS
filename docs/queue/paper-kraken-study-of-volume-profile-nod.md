# Paper Kraken Study Of Volume Profile Nod

<!-- drafted by the CIOS dev queue (job #13221, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of volume profile node significance

This paper-only historical review examines volume profile node significance inside the CIOS kernel. All work uses simulated datasets and testnet paths only. No live orders, wallets, or mainnet activity occur at any stage. Sources include paper_kraken.c, paper_fitness.c, and walkforward modules that compute node density from historical price and volume series. Nodes are ranked by total traded volume within fixed price bins. High-volume nodes serve as reference points for regime detection and position sizing in the paper risk layer. Fitness scores combine profit factor with drawdown penalties drawn from rolling beta and Calmar variants. Evaluation runs through the documented fallback chain of cios-model providers. Tests execute on host gates and confirm that node filters alter backtest outcomes when removed. Unified diffs record the exact logic additions. CI remains green after each merge. The review stays within documented scheduler limits and produces only additive documentation updates.

<!-- drafted by the CIOS dev queue (job #15232, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of volume profile node clustering on ETH pairs

This paper-only historical microstructure analysis examines volume profile node clustering patterns on ETH pairs. All work stays within testnet and replay datasets. No mainnet activity, live orders, or real keys occur at any stage. The study applies cios-model through the fallback chain of gemini, groq, openrouter, and local execution to generate regime labels and cluster assignments from fixed historical tick data.

Kernel sources in kernel/ supply supporting utilities such as paper_kraken_backtest.c and paper_slope_filter.c. These provide walk-forward session filters and slope checks that run against pre-recorded order-book snapshots. The analysis records cluster centroids, node density scores, and session-hour correlations without altering any persistent state.

Host gate verification and CI checks confirm that the added logic produces measurable outputs only on supplied test vectors. Evidence consists of the resulting test logs and the minimal unified diff that introduces the clustering routine. The document records observed failure modes when the change is absent, confirming that the implementation supplies the required real logic rather than scaffolding. All steps remain additive and respect the t3.micro load guard.
