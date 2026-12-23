#include <math.h>
#include <float.h>

typedef struct {
    double sum;
    double sum_sq;
    size_t count;
} RollingStats;

void sharpe_init(RollingStats *s) {
    s->sum = 0.0;
    s->sum_sq = 0.0;
    s->count = 0;
}

void sharpe_push(RollingStats *s, double x) {
    s->sum += x;
    s->sum_sq += x * x;
    s->count++;
}

void sharpe_pop(RollingStats *s, double x) {
    if (s->count == 0) return;
    s->sum -= x;
    s->sum_sq -= x * x;
    s->count--;
    if (s->sum < 0.0 && s->sum > -1e-12) s->sum = 0.0;
    if (s->sum_sq < 0.0 && s->sum_sq > -1e-12) s->sum_sq = 0.0;
}

double sharpe_ratio(const RollingStats *s, double risk_free) {
    if (s->count < 2) return 0.0;
    double mean = s->sum / (double)s->count;
    double var = (s->sum_sq - s->count * mean * mean) / (double)(s->count - 1);
    if (var < 0.0) var = 0.0;
    double std = sqrt(var);
    if (std < DBL_EPSILON) return 0.0;
    return (mean - risk_free) / std;
}

double sharpe_rolling(const double *returns, size_t n, size_t window, double risk_free) {
    if (n < window || window < 2) return 0.0;
    RollingStats s;
    sharpe_init(&s);
    for (size_t i = 0; i < window; i++) sharpe_push(&s, returns[i]);
    double best = sharpe_ratio(&s, risk_free);
    for (size_t i = window; i < n; i++) {
        sharpe_pop(&s, returns[i - window]);
        sharpe_push(&s, returns[i]);
        double r = sharpe_ratio(&s, risk_free);
        if (r > best) best = r;
    }
    return best;
}
