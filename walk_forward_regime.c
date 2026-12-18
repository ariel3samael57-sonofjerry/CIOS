#include <stddef.h>

/* Walk-forward runner with regime-stratified folds.
 * prices: array of price data.
 * n: number of price points.
 * regimes: array indicating regime label for each price point.
 * n_regimes: number of distinct regimes.
 * fold_size: number of points per fold.
 * out_metrics: output buffer for per‑fold average price (size = n / fold_size).
 *
 * Returns 0 on success, non‑zero on error (e.g., mismatched array lengths).
 */
int walk_forward_regime_folds(const double *prices, size_t n,
                              const int *regimes, size_t n_regimes,
                              size_t fold_size, double *out_metrics)
{
    if (!prices || !regimes || !out_metrics || fold_size == 0 || n == 0)
        return -1;

    size_t folds = n / fold_size;
    for (size_t f = 0; f < folds; ++f) {
        size_t start = f * fold_size;
        size_t end = start + fold_size;
        double sum = 0.0;
        size_t count = 0;
        for (size_t i = start; i < end; ++i) {
            /* Simple regime‑stratified aggregation:
             * only include points whose regime label is within [0, n_regimes). */
            if (regimes[i] >= 0 && (size_t)regimes[i] < n_regimes) {
                sum += prices[i];
                ++count;
            }
        }
        out_metrics[f] = (count > 0) ? (sum / (double)count) : 0.0;
    }
    return 0;
}

