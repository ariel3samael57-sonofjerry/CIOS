# Paper Study Of Slippage Distribution Acr

<!-- drafted by the CIOS dev queue (job #4300, model tier large); merged on green CI, reported -->
## Paper study of slippage distribution across order sizes

Historical analysis of slippage in paper trading environments shows consistent patterns across simulated order sizes. Data from testnet runs indicate that smaller orders experience lower average slippage due to reduced market impact. Larger simulated orders exhibit higher variance and tail events even when executed against historical order books. The study limits scope to past records and avoids any live execution paths. Models run through the cios-model fallback sequence to maintain stability during repeated backtests. Results remain confined to documented test vectors and do not extend to real capital or production networks. Distribution metrics highlight that slippage scales nonlinearly with size in the examined datasets. Further review of these historical traces supports refinement of risk parameters within the paper-only framework. All observations derive from archived testnet logs and prior simulation outputs.
