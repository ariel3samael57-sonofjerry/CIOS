# Draft Units Aware Vector Type Spec For S

<!-- drafted by the CIOS dev queue (job #2571, model tier large); merged on green CI, reported -->
## Draft units-aware vector type spec for Skynet

This research document outlines a units-aware vector type for the Skynet linear algebra layer. The design supports simulation roadmaps in evolve and paper backtest modules. Vectors carry explicit unit metadata alongside numeric components to prevent dimension errors during matrix operations and Monte Carlo runs.

Core elements include a base vector struct with fixed-size arrays for values and a parallel unit tag array. Operations such as addition and dot product enforce unit compatibility at compile time where possible and at runtime otherwise. Scalar multiplication updates units according to defined rules without altering the underlying numeric path.

Integration targets kernel learn and fitness modules first. Portable C11 code paths remain unchanged while Skynet handles higher-level type checks. Fallback model chains ensure generation continues if primary inference is unavailable. All work stays within paper and testnet bounds with no external network calls or live execution.

The spec prioritizes minimal state and clear error paths. Future extensions cover tensor ranks and automatic unit inference from context. Implementation begins after review of existing bcache and slab patterns for memory layout.
