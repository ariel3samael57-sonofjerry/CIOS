# Paper Kraken History Study Of Seasonal V

<!-- drafted by the CIOS dev queue (job #11093, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of seasonal volume effects

Paper Kraken performs history study of seasonal volume effects through paper-only analysis. The report draws on kernel components such as paper_kraken.c, paper_regime.c, and walkforward.c to examine volume patterns across defined time windows. All processing stays within test vectors and simulated data sets. No mainnet access, real wallets, keys, or live orders are used at any stage.

The study applies fixed-point fitness calculations and regime filters to isolate seasonal signals. Metrics include drawdown checks and partial fill models from paper_partial_fill.c and paper_drawdown.c. Output remains confined to local logs and CI test results. Evidence consists of passing host gate runs and unified diffs that add the required logic to the target file. Tests fail without the change and pass after application. The document records only these controlled steps and their measured outcomes.
