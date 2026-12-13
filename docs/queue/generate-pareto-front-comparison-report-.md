# Generate Pareto Front Comparison Report 

<!-- drafted by the CIOS dev queue (job #9202, model tier large); merged on green CI, reported -->
## Generate Pareto front comparison report for 20 paper strategies

The report generator runs entirely in paper mode and produces comparison output for exactly twenty strategies drawn from the kernel fitness modules. It invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution only when prior steps return no usable result. All data paths remain inside test vectors and backtest walk-forward routines; no network calls reach live exchanges or wallets. 

The implementation adds a single entry point that loads the twenty strategy parameter sets, computes Pareto fronts via the existing pareto_front and pareto_refine functions, and writes a plain text summary to the designated queue directory. Tests exercise the full path with synthetic return series and confirm that removal of the new logic causes immediate failure on the host gate. The change is limited to one source file plus the matching test vector, keeps total added lines under thirty, and passes CI only after the gate reports green. Evidence consists of the failing test output before the edit and the passing output after the edit.
