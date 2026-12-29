# Requeue 3755 Paper Equity Curve Monte Ca

<!-- drafted by the CIOS dev queue (job #17574, model tier mid); merged on green CI, reported -->
## Design
The paper equity curve Monte-Carlo perturbation test extends existing freestanding C11 modules to evaluate drawdown and fitness under controlled noise. It builds on monte_carlo_drawdown.c for equity series analysis, cios_monte_carlo.c for the fixed RNG seed, and paper_mae.c for mean absolute error on curves. The design routes perturbations through paper_risk.c and fitness_drawdown.c to compute tail metrics without altering live paths. 

Kernel sources remain in kernel/ with all changes limited to paper-only stubs. The test integrates regime_switch.c and walkforward.c outputs to generate synthetic sequences, then applies fixed-point scaling from evolve.c. Acceptance requires failing tests on the prior implementation and green CI after the minimal addition. Only additive documentation and logic updates are permitted, preserving the 0.99.0 kernel structure and avoiding any mainnet references.
