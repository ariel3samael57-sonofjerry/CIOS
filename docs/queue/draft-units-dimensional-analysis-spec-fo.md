# Draft Units Dimensional Analysis Spec Fo

<!-- drafted by the CIOS dev queue (job #1717, model tier tiny); merged on green CI, reported -->
## Draft units/dimensional analysis spec for SEAL numeric types

This section outlines a paper design for adding units and dimensional analysis to SEAL numeric types inside the CIOS kernel. The feature targets an engineering calculator language extension that operates only on test vectors and simulated workloads. SEAL numeric values would carry an attached dimension tag drawn from a fixed set of base units such as length, mass, time, and current. Arithmetic operations would check dimensional compatibility at evaluation time and reject mismatched expressions before any result is produced.

The design keeps the implementation inside existing kernel structures already present in files such as kernel/learn.c and kernel/evolve.c. No new device drivers or network stacks are required. Dimension tables remain small and are stored in read-only kernel memory after boot. Conversion between compatible units occurs through simple scalar multiplication factors that are also held in static tables. Error paths return a distinct invalid-dimension status rather than numeric results.

All processing stays within the freestanding C11 environment used by the rest of the kernel. The feature is intended for offline calculator sessions only and never interacts with external networks or persistent storage beyond the journal already provided by kernel/journal.c. Future test vectors can exercise the dimension checker without altering scheduler behavior or heap layout. The approach favors minimal added code paths and reuses the existing expression evaluator.

<!-- drafted by the CIOS dev queue (job #2778, model tier large); merged on green CI, reported -->
## Draft units/dimensional analysis spec for AI lang numerics module

This research document outlines a minimal units and dimensional analysis feature for the numerics module in the AI language. The goal is to support future compiler work on cios-cc while remaining restricted to paper and testnet environments. The module will attach unit metadata to numeric values at the type level. Supported base units include length, mass, time, and current. Derived units form through multiplication and division rules enforced during expression evaluation.

The analysis pass runs after parsing and before code generation. It tracks dimensions in a compact table stored alongside existing numeric literals. Mismatched dimensions trigger a compile-time diagnostic without altering runtime behavior. Fallback model chain for any external review steps uses cios-model first, then gemini, groq, openrouter, and local only when prior options are unavailable.

Integration targets the existing kernel numerics paths in shell and cc modules. No new runtime storage is introduced. The design keeps changes additive and limited to the compiler front end. Validation occurs through static test vectors that exercise unit propagation on simple arithmetic expressions. All work stays within documented CIOS constraints for documentation artifacts.

<!-- drafted by the CIOS dev queue (job #6947, model tier large); merged on green CI, reported -->
## Draft units/dimensional-analysis spec for CIOS contracts

This section defines a units and dimensional-analysis layer for CIOS contract evaluation on paper and testnet environments. The layer enforces consistent physical and financial units across fitness metrics, risk parameters, and regime filters. Core scalars carry explicit dimension tags for profit, maximum drawdown, turnover, expected shortfall, and volatility. Functions such as multi-objective paper fitness and fixed-point evolve fitness receive tagged inputs and reject dimension mismatches before any numeric reduction occurs.

The implementation adds a small type-checked wrapper around existing double-precision paths in the kernel. Validation occurs at entry points for paper backtests, Monte Carlo runs, and walk-forward anchors. Mismatched units trigger an immediate diagnostic return rather than silent numeric drift. Test vectors exercise each tagged path with deliberately inconsistent inputs to confirm rejection behavior. Host gate execution and CI runs must both pass with the new checks active. Evidence consists of failing test output prior to the change and passing output after the minimal diff is applied. All activity remains restricted to paper data and local testnet simulators.

<!-- drafted by the CIOS dev queue (job #9900, model tier large); merged on green CI, reported -->
## Draft units/dimensional analysis spec for Skynet numerics

This document defines a paper-only capability for dimensional analysis of numeric values inside Skynet components. All quantities remain confined to testnet or simulated environments. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

Core units include base currency for equity curves, fractional returns expressed in parts per unit, volatility in annualized standard deviation, maximum drawdown as a ratio of peak equity, and turnover counted in position changes per period. Derived metrics such as profit factor, Calmar ratio, and expected shortfall carry explicit dimension tags that the analysis layer must verify before any fitness evaluation proceeds.

The specification requires an implementation path that begins with cios-model and falls back through gemini, groq, openrouter, and local execution only when prior stages are unavailable. Real logic must reside in the target module. Acceptance depends on failing tests that become passing only after the change, followed by host gate review and green CI status. Evidence consists of captured test output together with the applied diff.

Dimensional checks prevent unit mismatches during walk-forward expansion, Monte Carlo robustness runs, and regime detection. Every numeric flow records its input and output dimensions at call boundaries. The approach stays additive to existing kernel sources and respects load limits on constrained hardware.

<!-- drafted by the CIOS dev queue (job #10188, model tier large); merged on green CI, reported -->
## Draft units/dimensional analysis spec for Skynet numeric types

This research document examines language capabilities for adding units and dimensional analysis to numeric types in Skynet kernel components. Current numeric handling in fitness, risk, and Monte Carlo modules processes values such as returns, equity curves, and drawdowns without explicit unit tracking. The proposal targets prevention of mismatches between quantities expressed in different scales during paper-only backtests and regime analysis. All work stays limited to testnet and simulated environments with no connection to live systems. The spec explores extensions that remain additive to existing freestanding C11 sources and preserve compatibility with portable allocators and journal facilities. Validation depends on tests that expose errors only when the dimensional layer is absent. Changes must keep total output minimal while satisfying host gate checks and continuous integration requirements. Evidence collection includes execution logs confirming test behavior before and after any modification. The effort aligns with observed success patterns in test vector tasks and avoids patterns that previously produced non-applicable patches.

<!-- drafted by the CIOS dev queue (job #15910, model tier large); merged on green CI, reported -->
## Draft units/dimensional analysis spec for Skynet numerics (ENGRES)

This research document outlines the required operators for units and dimensional analysis within Skynet numerics under the ENGRES module. The specification targets freestanding C11 kernel sources in kernel/engres.c and related fitness and paper modules. All work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, secrets, or live trading permitted.

Core operators include addition and subtraction restricted to identical dimensions, multiplication and division that combine or cancel base units, and exponentiation limited to integer powers on dimensionless quantities. Comparison operators enforce strict dimensional equality before numerical evaluation. Conversion functions map between compatible unit systems while preserving exact fixed-point representations. Validation routines reject mismatched dimensions at compile or runtime checks.

The design integrates with existing evolve fitness calculations, paper drawdown metrics, and regime filters. Required tests exercise each operator on sample vectors from kernel/paper_fitness.c and kernel/fitness.c. Failures must surface without the implementation change. Evidence consists of passing host gate output plus CI results after the minimal diff is applied. The approach follows additive documentation rules and avoids any scaffolding or comment-only entries.

<!-- drafted by the CIOS dev queue (job #12289, model tier large); merged on green CI, reported -->
## Draft Units and Dimensional Analysis Specification for AI Lang Numerics

Engineering applications in CIOS version 0.99.0 require strong compile-time and runtime dimensional verification to prevent numerical unit mismatches. The kernel currently contains an initial verification baseline in kernel/engres.c, but higher-level AI lang contracts running in paper and testnet modes require a formalized unit-typing system.

This specification defines dimensional vectors across foundational engineering dimensions: length, mass, time, electric current, temperature, amount of substance, and luminous intensity. Numerical literals in AI lang must associate with an explicit integer exponent vector representing these dimensions. Compound dimensions derive automatically through algebraic addition and subtraction of exponent tuples during multiplication and division operations.

Additive operations, including addition, subtraction, and comparison, require exact dimensional equivalence. Any attempt to combine incompatible dimensions must trigger a compile-time dimensional fault in cios-cc or fail validation during contract ingestion. Dynamic evaluations rely on explicit conversion routines rather than implicit casting.

Integration with the kernel runtime occurs through deterministic gating mechanisms similar to kernel/det3_gate.c and system metrics in kernel/engres.c. Testnet contracts and paper backtest pipelines must reject unverified dimensional signatures prior to VM deployment. Contract deployment stubs in kernel/local_vm_deploy.c and testnet verifiers in kernel/testnet_checker.c will enforce these validation checks before bytecode execution commences.

Dimensional metadata must persist in compiled bytecode headers without increasing the execution footprint of freestanding kernel routines. This design guarantees unit safety across simulated sensor inputs, position sizing routines, and telemetry buffers while strictly adhering to paper-only execution rules.
