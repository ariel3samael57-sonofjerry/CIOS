# Engres Write Gap Report For Floating Poi

<!-- drafted by the CIOS dev queue (job #17367, model tier mid); merged on green CI, reported -->
## [requeue #8469] ENGRES: Write Gap Report for Floating-Point Determinism Rules  

The ENGRES module must generate a deterministic gap report that documents every deviation from the prescribed floating-point rules used in engineering calculations. The report is intended for paper-only or testnet environments; it must never reference real wallets, main-net keys, or live trading data.  

The report includes:  

1. **Rule identifier** - a short tag such as `FP_ADD_EXACT` or `FP_MUL_ROUND`.  
2. **Observed value** - the actual result produced by the kernel's floating-point unit.  
3. **Expected value** - the mathematically exact result computed with arbitrary-precision reference code.  
4. **Delta** - absolute and relative differences, expressed in units of least-significant-bit (ULP).  
5. **Context** - source file, line number, and calling function where the operation occurred.  

The generation routine walks the kernel's execution trace, extracts each floating-point operation, and compares it against the reference. Any delta exceeding the configured tolerance (default 0.5ULP) is logged as a gap. The final report is written to the virtual console and to a read-only file in `/var/log/engres_gap.txt`.  

All logging respects the host-gate policy: the report is only emitted when the CI host gate is green, and the accompanying unit test `test_engres_gap_report` fails until this logic is present. This ensures that the gap report is both verifiable and safe for paper-only deployment.
