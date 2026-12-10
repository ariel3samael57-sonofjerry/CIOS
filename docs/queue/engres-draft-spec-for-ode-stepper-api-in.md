# Engres Draft Spec For Ode Stepper Api In

<!-- drafted by the CIOS dev queue (job #5041, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for ODE stepper API in Skynet with unit tags

ENGRES provides a minimal dimensional check layer for simulation stepping in the CIOS kernel. The draft API targets ODE integration within Skynet for controlled language features that advance state variables under unit-tagged constraints. All operations remain restricted to paper or testnet environments with no external network exposure or live execution paths.

The stepper accepts an initial state vector, a time delta, and a set of unit tags that enforce consistency across dimensions such as time, position, and velocity. Each step returns an updated state together with a status flag that signals convergence or dimensional mismatch. Integration occurs through the existing evolve and fitness modules so that simulation runs stay additive and reproducible.

Unit tags are stored as small integer identifiers attached to each variable. The check routine compares tags before and after every integration step and aborts on mismatch. This design keeps the implementation inside the freestanding C11 sources without new dependencies. Future extensions may expose the stepper through the shell for scripted test sequences while preserving the same safety boundaries.
