# Paper Study Of Liquidity Regime Shifts O

<!-- drafted by the CIOS dev queue (job #2228, model tier mid); merged on green CI, reported -->
## Paper study of liquidity regime shifts on BTC order book depth

This report reviews historical microstructure data on Bitcoin order book depth to identify liquidity regime shifts. Archival snapshots from prior periods supply the sole input for analysis. Depth metrics track cumulative volume at successive price levels on both bid and ask sides. Regime transitions appear as abrupt changes in average depth, spread width, and order arrival rates. Statistical filters applied to time stamped records isolate high liquidity intervals from sparse ones. Observed patterns align with documented volatility clusters in earlier market data. All processing stays within paper records and testnet simulations. No mainnet activity, live orders, or external keys enter the workflow. The resulting classification supports offline study of depth dynamics without reference to current execution environments. Further cross checks against published microstructure literature refine the regime boundaries. Output remains limited to summary tables of historical intervals.
