// Execution quality scoring for paper trade reports.
// Computes a score (0-100) where higher is better.
// Slippage is expressed as a signed percentage (e.g., -0.5 for -0.5%).
// Latency is in milliseconds.
// The scoring formula penalizes absolute slippage and latency.
//   penalty = |slippage| * 10 + latency * 0.1
//   score = max(0, 100 - penalty)
// This simple model provides a deterministic metric for test validation.

double compute_execution_quality(double slippage_percent, double latency_ms) {
    double penalty = (slippage_percent < 0 ? -slippage_percent : slippage_percent) * 10.0
                     + latency_ms * 0.1;
    double score = 100.0 - penalty;
    if (score < 0.0) {
        score = 0.0;
    }
    return score;
}
 
// Exported symbol for external linkage (if needed).
__attribute__((visibility("default")))
double execution_quality(double slippage_percent, double latency_ms) {
    return compute_execution_quality(slippage_percent, latency_ms);
}
 
// End of file.
