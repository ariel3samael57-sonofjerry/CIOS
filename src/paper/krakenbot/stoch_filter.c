#include <stdlib.h>
#include "stoch_filter.h"

void stoch_default_config(stoch_config *cfg) {
    if (!cfg) return;
    cfg->k_period = 14;
    cfg->k_smooth = 3;
    cfg->d_period = 3;
    cfg->oversold = 20.0;
    cfg->overbought = 80.0;
    cfg->within = 3;
}

static int cfg_ok(const stoch_config *c) {
    return c->k_period >= 1 && c->k_smooth >= 1 && c->d_period >= 1 && c->within >= 1 &&
           c->oversold >= 0.0 && c->overbought <= 100.0 && c->oversold < c->overbought;
}

/* Trailing SMA of x over p bars starting at index `start` (values before
 * start + p - 1 are left as-is). */
static void sma_from(const double *x, double *out, size_t n, size_t start, size_t p) {
    double sum = 0.0;
    for (size_t i = start; i < n; i++) {
        sum += x[i];
        if (i >= start + p) sum -= x[i - p];
        if (i + 1 >= start + p) out[i] = sum / (double)p;
    }
}

long stoch_compute(const double *high, const double *low, const double *close, size_t n,
                   const stoch_config *cfg, double *k, double *d) {
    stoch_config c;
    if (cfg) c = *cfg; else stoch_default_config(&c);
    if (!high || !low || !close || !k || !d || !cfg_ok(&c)) return -1;
    size_t kp = (size_t)c.k_period, ks = (size_t)c.k_smooth, dp = (size_t)c.d_period;
    size_t first = kp - 1 + ks - 1 + dp - 1;
    if (n <= first) return -1;
    double *raw = malloc(n * sizeof *raw);
    if (!raw) return -1;
    for (size_t i = 0; i < n; i++) {
        raw[i] = 50.0;
        k[i] = 50.0;
        d[i] = 50.0;
        if (i + 1 < kp) continue;
        double hi = high[i], lo = low[i];
        for (size_t j = i + 1 - kp; j < i; j++) {
            if (high[j] > hi) hi = high[j];
            if (low[j] < lo) lo = low[j];
        }
        raw[i] = (hi > lo) ? 100.0 * (close[i] - lo) / (hi - lo) : 50.0;
    }
    sma_from(raw, k, n, kp - 1, ks);
    sma_from(k, d, n, kp - 1 + ks - 1, dp);
    free(raw);
    return (long)first;
}

int stoch_cross_at(const double *k, const double *d, size_t n, size_t i, size_t first_valid,
                   const stoch_config *cfg) {
    stoch_config c;
    if (cfg) c = *cfg; else stoch_default_config(&c);
    if (!k || !d || i >= n || i < first_valid + 1) return 0;
    double k0 = k[i - 1], d0 = d[i - 1], k1 = k[i], d1 = d[i];
    if (k0 <= d0 && k1 > d1 && k0 <= c.oversold) return 1;
    if (k0 >= d0 && k1 < d1 && k0 >= c.overbought) return 2;
    return 0;
}

long stoch_prune_entries(const double *high, const double *low, const double *close, size_t n,
                         const stoch_config *cfg, stoch_side side,
                         size_t *entries, size_t n_entries) {
    stoch_config c;
    if (cfg) c = *cfg; else stoch_default_config(&c);
    if (!entries && n_entries) return -1;
    double *k = malloc((n ? n : 1) * sizeof *k), *d = malloc((n ? n : 1) * sizeof *d);
    if (!k || !d) { free(k); free(d); return -1; }
    long first = stoch_compute(high, low, close, n, &c, k, d);
    if (first < 0) { free(k); free(d); return -1; }
    int want = (side == STOCH_SIDE_LONG) ? 1 : 2;
    size_t kept = 0;
    for (size_t j = 0; j < n_entries; j++) {
        size_t t = entries[j];
        int ok = 0;
        if (t < n) {
            size_t lo = (t + 1 >= (size_t)c.within) ? t + 1 - (size_t)c.within : 0;
            for (size_t i = lo; i <= t && !ok; i++)
                ok = stoch_cross_at(k, d, n, i, (size_t)first, &c) == want;
        }
        if (ok) entries[kept++] = t;
    }
    free(k);
    free(d);
    return (long)kept;
}
