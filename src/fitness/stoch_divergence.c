#include <stddef.h>

double stoch_divergence_score(const double *closes, size_t n, int period) {
    if (n < (size_t)period + 1) return 0.0;
    double sum = 0.0;
    for (size_t i = period; i < n; ++i) {
        double hh = closes[i], ll = closes[i];
        for (int j = 0; j < period; ++j) {
            if (closes[i - j] > hh) hh = closes[i - j];
            if (closes[i - j] < ll) ll = closes[i - j];
        }
        double k = (hh == ll) ? 50.0 : 100.0 * (closes[i] - ll) / (hh - ll);
        double prev_k = (hh == ll) ? 50.0 : 100.0 * (closes[i-1] - ll) / (hh - ll);
        if ((k > 80.0 && prev_k < 20.0) || (k < 20.0 && prev_k > 80.0)) sum += 1.0;
    }
    return sum / (double)(n - period);
}
