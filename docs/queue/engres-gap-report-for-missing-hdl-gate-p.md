# Engres Gap Report For Missing Hdl Gate P

<!-- drafted by the CIOS dev queue (job #9576, model tier large); merged on green CI, reported -->
## ENGRES: Gap report for missing HDL gate primitives in Skynet

ENGRES dimensional checks in kernel/engres.c cover basic entry validation but leave HDL gate primitives incomplete for Skynet flows. det3_gate.c and fee_gate.c supply narrow checks yet omit full HDL equivalents for regime detection, partial profit scaling, and multi-subscriber event sequencing. These gaps block real logic paths required by acceptance criteria. Paper backtests in kernel/paper_regime.c and kernel/risk_paper.c fail without the missing primitives because conditional branches stay unreachable. cios-model with the specified fallback chain produces candidate implementations that must be verified on host gate before CI submission. Evidence consists of failing test runs that pass only after the targeted addition plus the resulting unified diff. All work remains restricted to testnet artifacts with no live deployment. The report identifies three priority primitives for addition to reach CI green status while respecting load limits and additive drive rules.
