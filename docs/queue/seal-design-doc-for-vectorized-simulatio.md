# Seal Design Doc For Vectorized Simulatio

<!-- drafted by the CIOS dev queue (job #9263, model tier large); merged on green CI, reported -->
## SEAL: Design doc for vectorized simulation stepper primitive

SEAL adds a vectorized simulation stepper primitive to CIOS 0.99.0 for engineering workloads on paper or testnet only. The primitive operates in kernel/ with freestanding C11 sources and integrates existing components such as evolve.c for fixed-point fitness, monte_carlo.c for robustness checks, and paper_backtest.c for regime evaluation. It processes batches of state vectors through deterministic steps without live orders or keys. Real logic replaces any prior placeholders so that tests fail until the stepper and its call sites are present. Acceptance requires the change to pass host gate checks plus full CI green status with evidence from test output and the applied unified diff. The design stays additive, uses minimal diffs, and targets mid-remote paths for stability. Scheduler metrics favor test_vectors and related milestones to guide rollout. All activity remains within documented kernel limits and avoids any mainnet exposure.
