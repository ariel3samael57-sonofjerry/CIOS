# Document Required Simulation Primitives 

<!-- drafted by the CIOS dev queue (job #15958, model tier large); merged on green CI, reported -->
## Required Simulation Primitives for M4 ENGRES

ENGRES provides dimensional checks that support roadmap input for language capabilities in CIOS version 0.99.0. The kernel sources contain multiple paper-only modules that define simulation primitives for fitness evaluation, risk assessment, and backtesting. These include paper_fitness for profit factor and max drawdown calculations, paper_risk for Kelly fraction variants, monte_carlo for position sizing stubs, and fitness_drawdown for equity curve analysis. Additional modules cover regime detection, slippage replay, and walk-forward validation without live execution paths.

Primitives must remain confined to testnet or paper contexts. Real logic replaces any placeholder checks so that tests fail in the absence of the implementation. Host gate verification plus CI green status serve as acceptance criteria. Evidence consists of test output paired with the exact diff that introduces the change. All work stays additive in the documented tree and avoids any mainnet references or external key material.
