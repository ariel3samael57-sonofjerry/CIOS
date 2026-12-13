# Engres Draft Units Dimensional Analysis 

<!-- drafted by the CIOS dev queue (job #9127, model tier large); merged on green CI, reported -->
## ENGRES: Draft units/dimensional analysis spec for simulation stepping

ENGRES provides a minimal dimensional check for simulation stepping in the CIOS kernel. The check enforces unit consistency across paper-only backtests and testnet runs. It operates on fixed-point values drawn from kernel sources such as evolve.c and paper_fitness.c. The routine accepts expected edge, round-trip fee, and volatility inputs, then returns a boolean result that gates further stepping. All operations remain inside freestanding C11 with no external dependencies.

The spec requires the check to execute before any Monte Carlo or walk-forward loop. Failure of the dimensional test aborts the current simulation step without side effects. Integration targets kernel/engres.c and related fitness modules. Evidence consists of host-gate output plus a unified diff that adds the logic and a failing test case that passes only after the change. The implementation uses the cios-model fallback chain of gemini, groq, openrouter, then local. All activity stays on paper or testnet.
