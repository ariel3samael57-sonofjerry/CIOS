#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double rsi;
    double ret;
} Sample;

static double mean(const double *v, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += v[i];
    return n ? s / (double)n : 0.0;
}

static double sharpe(const double *rets, size_t n) {
    if (n < 2) return 0.0;
    double mu = mean(rets, n);
    double var = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = rets[i] - mu;
        var += d * d;
    }
    var /= (double)(n - 1);
    double sd = var > 0.0 ? __builtin_sqrt(var) : 0.0;
    return sd > 0.0 ? mu / sd : 0.0;
}

double optimize_rsi_threshold(const Sample *samples, size_t n,
                              double lo, double hi, int steps) {
    if (n == 0 || steps < 2) return (lo + hi) * 0.5;
    double best = (lo + hi) * 0.5;
    double best_score = -1e18;
    for (int i = 0; i < steps; i++) {
        double thr = lo + (hi - lo) * (double)i / (double)(steps - 1);
        double rets[1024];
        size_t cnt = 0;
        for (size_t j = 0; j < n && cnt < 1024; j++) {
            if (samples[j].rsi < thr) rets[cnt++] = samples[j].ret;
        }
        double sc = sharpe(rets, cnt);
        if (sc > best_score) {
            best_score = sc;
            best = thr;
        }
    }
    return best;
}
