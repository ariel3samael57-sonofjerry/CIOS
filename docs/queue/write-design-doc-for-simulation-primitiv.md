# Write Design Doc For Simulation Primitiv

<!-- drafted by the CIOS dev queue (job #15045, model tier large); merged on green CI, reported -->
## Design Doc for Simulation Primitives in Skynet

Skynet simulation primitives provide fixed-point and paper-only mechanisms for regime detection, walk-forward validation, and risk sizing inside the CIOS kernel. The primitives reside in kernel/ files that already contain monte_carlo stubs, paper_drawdown checks, walkforward anchors, and fitness evaluators. Each primitive accepts only historical or synthetic arrays and returns scalar metrics without side effects on real devices.

Design requires that every new primitive be added through a minimal unified diff that passes the existing test_vectors job before any broader CI run. Changes must remain additive; no existing source lines are removed. All numeric work uses the fixed-point helpers already present in kernel/fixed_sqrt.c and kernel/fp_sqrt.c. Paper-only guards, identical to those in kernel/paper_risk.c and kernel/paper_position_manager.c, prevent any path that could reach live hardware or external networks.

Integration occurs by extending the call sites in kernel/evolve.c and kernel/learn.c. Acceptance is measured by a failing test that becomes passing once the diff is applied, followed by green scheduler output for kind test_vectors. The resulting document records the exact diff, the test command, and the observed metric improvement while staying inside the 300-word limit.
