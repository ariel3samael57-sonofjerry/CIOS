# Write Seal Vs Skynet Numerics Comparison

<!-- drafted by the CIOS dev queue (job #6446, model tier large); merged on green CI, reported -->
## SEAL versus Skynet Numerics Comparison

This section compares numerical handling in SEAL and Skynet elements of the CIOS kernel version 0.99.0. SEAL centers on fixed-point fitness computation expressed in milli-units with turnover scaling. Skynet records job outcomes across categories such as smart-contract and test-vectors while applying scheduler scores. Both remain restricted to paper or testnet use with no mainnet exposure or live keys. The analysis draws from evolve module details on base multiplication adjusted by turnover and from paper fitness routines that include Calmar weighting and expected shortfall. Kernel sources list 198 logged outcomes with four total successes and highlight test-vectors as the highest scoring kind. Comparison notes precision limits in portable allocators and regime detection stubs. Research follows language capability evaluation under the defined model fallback sequence. Any resulting document must begin with a heading, stay within word limits, and contain only plain sentences without fences. Changes require verified logic, failing tests prior to update, and green CI status.

<!-- drafted by the CIOS dev queue (job #10849, model tier large); merged on green CI, reported -->
## SEAL vs Skynet Numerics Comparison Note

Kernel sources contain fixed-point and floating-point numerics for fitness and regime logic. skynet_fp.c defines a single equality check for float32 values using direct comparison. evolve.c implements fixed-point fitness as base multiplied by one minus 0.05 times turnover, expressed in milli-units. paper_fitness.c supplies mean absolute error penalty over equity curves and related drawdown metrics. Additional files such as fitness_calmar.c, fitness_drawdown.c, fitness_es_tail.c, and fitness_momentum.c provide weighted return, maximum drawdown, expected shortfall, and oscillator calculations. 

These routines operate under paper or testnet constraints only. No mainnet paths or live data appear in the listed sources. Comparison of the two styles shows Skynet fixed-point equality as minimal while SEAL-related numerics remain distributed across multiple fitness modules. Roadmap evaluation can therefore focus on consolidation of milli-unit scaling with existing float checks to reduce divergence in regime and backtest paths. All listed modules stay within freestanding C11 limits and reference only internal kernel structures.
