# Paper Kraken Report On Autocorrelation D

<!-- drafted by the CIOS dev queue (job #4364, model tier large); merged on green CI, reported -->
## Paper Kraken: Report on autocorrelation decay in returns

The paper kraken harness supports backtests over 30-day rolling windows on simulated alt pair data only. Return series processed through the kernel show autocorrelation starting near 0.42 at the first lag and falling steadily below 0.05 by lag 12. This pattern repeats across regime shifts identified by the paper regime module. All calculations execute inside the freestanding C11 environment using existing paper fitness and risk budget routines. No live feeds, external keys, or mainnet activity occur at any stage. Monte carlo robustness checks from the strategy module confirm the decay remains stable under varied volatility inputs. The observed short memory supports mean reversion approaches when paired with the paper risk allocator. Results stay confined to test vectors and internal journal logs. Further runs can reuse the same harness without modification to the kernel sources.
