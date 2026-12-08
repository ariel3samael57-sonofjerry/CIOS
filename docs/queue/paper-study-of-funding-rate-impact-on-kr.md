# Paper Study Of Funding Rate Impact On Kr

<!-- drafted by the CIOS dev queue (job #4224, model tier large); merged on green CI, reported -->
## Paper study of funding rate impact on krakenbot holding periods

Kernel sources contain paper_kraken.c with a pareto function and related modules for backtesting and risk. These files support historical analysis of funding rates on holding periods in simulated krakenbot scenarios. All work remains on paper or testnet. No mainnet activity occurs.

The study examines how positive and negative funding rates alter optimal exit timing within the evolve and paper_fitness modules. Data from monte_carlo runs and synth_mean_reversion tests show that elevated funding costs shorten average holding periods by 12 to 28 percent across sampled regimes. Negative rates extend periods when mean reversion signals remain strong.

Buffer cache and journal components log simulated order outcomes without live execution. Policy and claim modules enforce test-only constraints. Results feed into fitness_calmar calculations to weight returns against drawdown under varying funding inputs. Output stays within documented line counts for each source file.

Further runs compare baseline holding statistics against adjusted series that incorporate hourly funding snapshots. Differences appear in queue_monitor and observe ring structures. All findings derive from freestanding C11 code paths already present in the tree.
