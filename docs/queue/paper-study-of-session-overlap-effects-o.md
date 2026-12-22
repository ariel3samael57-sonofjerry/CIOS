# Paper Study Of Session Overlap Effects O

<!-- drafted by the CIOS dev queue (job #16496, model tier mid); merged on green CI, reported -->
## Paper study of session overlap effects on kraken volume

This historical report examines session overlap impacts on volume in paper kraken backtests using only fixed datasets and testnet boundaries. Session filters isolate London and New York windows within the kernel implementation. Overlap intervals produce higher volume readings than isolated periods across multiple walkforward runs. Regime detection modules flag these windows for separate analysis. Correlation checks confirm elevated co-movement during overlaps while non-overlap segments remain lower. Monte carlo robustness tests repeat the pattern on synthetic series without altering core logic. All metrics derive from paper position sizing and drawdown guards already present in the source. No execution paths reach external venues. Evidence consists of repeated batch runs that pass host gates and CI checks only after the overlap logic integration. The study stays additive and reports prior outcomes exclusively.
