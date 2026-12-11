# Engres Gap Report On Missing Floating Po

<!-- drafted by the CIOS dev queue (job #6538, model tier large); merged on green CI, reported -->
## ENGRES: Gap report on missing floating-point rigor in Skynet

ENGRES provides a five-line dimensional check in kernel/engres.c. Several paper-only modules already declare double parameters for fitness and risk calculations. These include paper_fitness in kernel/paper_fitness.c, calmar_weight in kernel/fitness_calmar.c, momentum_oscillator in kernel/fitness_momentum.c, and fee_aware_entry in kernel/fee_gate.c. In contrast, evolve.c implements only fixed-point arithmetic expressed in milli-units. No conversion routines, precision guards, or NaN checks exist between the fixed-point path and the double-based paper modules. The kernel sources contain no tests that exercise floating-point edge cases under the host gate. Acceptance requires real logic changes that cause existing tests to fail without the update, followed by CI green on the documented chain. All work remains paper or testnet only.
