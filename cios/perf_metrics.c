#include <stdint.h>
#include <math.h>

typedef struct {
    double mean;
    double std;
    double sharpe;
    double sortino;
    double calmar;
} PerfMetrics;

typedef struct {
    double lower;
    double upper;
} CI;

typedef struct {
    CI sharpe;
    CI sortino;
    CI calmar;
} PerfMetricsCI;

static double mean(const double *x, size_t n) {
    if (n == 0) return 0.0;
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += x[i];
    return s / (double)n;
}

static double stddev(const double *x, size_t n) {
    if (n < 2) return 0.0;
    double m = mean(x, n);
    double s = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = x[i] - m;
        s += d * d;
    }
    return sqrt(s / (double)(n - 1));
}

static double downside_std(const double *x, size_t n) {
    if (n < 2) return 0.0;
    double m = mean(x, n);
    double s = 0.0;
    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        if (x[i] < m) {
            double d = x[i] - m;
            s += d * d;
            count++;
        }
    }
    if (count == 0) return 0.0;
    return sqrt(s / (double)count);
}

static double max_drawdown(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

PerfMetrics compute_metrics(const double *returns, const double *equity, size_t n) {
    PerfMetrics m = {0};
    if (n == 0) return m;
    m.mean = mean(returns, n);
    m.std = stddev(returns, n);
    double ds = downside_std(returns, n);
    m.sharpe = (m.std > 0) ? m.mean / m.std : 0.0;
    m.sortino = (ds > 0) ? m.mean / ds : 0.0;
    double cagr = (n > 1) ? pow(equity[n-1] / equity[0], 1.0 / (double)(n-1)) - 1.0 : 0.0;
    double mdd = max_drawdown(equity, n);
    m.calmar = (mdd > 0) ? cagr / mdd : 0.0;
    return m;
}

static double bootstrap_metric(const double *returns, const double *equity, size_t n, size_t seed, int metric_type) {
    // Simple LCG for deterministic bootstrap
    uint64_t state = seed;
    double *sample = (double*)calloc(n, sizeof(double));
    if (!sample) return 0.0;
    
    for (size_t i = 0; i < n; i++) {
        state = state * 6364136223846793005ULL + 1442695040888963407ULL;
        size_t idx = (size_t)((state >> 32) % n);
        sample[i] = returns[idx];
    }
    
    // Compute equity curve for this sample
    double *eq = (double*)calloc(n, sizeof(double));
    if (!eq) { free(sample); return 0.0; }
    eq[0] = 1.0;
    for (size_t i = 1; i < n; i++) {
        eq[i] = eq[i-1] * (1.0 + sample[i]);
    }
    
    PerfMetrics m = compute_metrics(sample, eq, n);
    double val = 0.0;
    if (metric_type == 0) val = m.sharpe;
    else if (metric_type == 1) val = m.sortino;
    else val = m.calmar;
    
    free(sample);
    free(eq);
    return val;
}

static CI compute_ci(const double *vals, size_t n, double alpha) {
    CI ci = {0};
    if (n == 0) return ci;
    
    // Simple selection sort for percentiles (n is small in bootstrap)
    double *sorted = (double*)malloc(n * sizeof(double));
    if (!sorted) return ci;
    for (size_t i = 0; i < n; i++) sorted[i] = vals[i];
    
    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            if (sorted[j] < sorted[i]) {
                double tmp = sorted[i];
                sorted[i] = sorted[j];
                sorted[j] = tmp;
            }
        }
    }
    
    size_t lower_idx = (size_t)((1.0 - alpha) / 2.0 * (double)n);
    size_t upper_idx = (size_t)((1.0 + alpha) / 2.0 * (double)n);
    if (lower_idx >= n) lower_idx = n - 1;
    if (upper_idx >= n) upper_idx = n - 1;
    
    ci.lower = sorted[lower_idx];
    ci.upper = sorted[upper_idx];
    free(sorted);
    return ci;
}

PerfMetricsCI bootstrap_ci(const double *returns, const double *equity, size_t n, size_t n_boot, size_t seed, double alpha) {
    PerfMetricsCI result = {0};
    if (n == 0 || n_boot == 0) return result;
    
    double *sharpe_vals = (double*)malloc(n_boot * sizeof(double));
    double *sortino_vals = (double*)malloc(n_boot * sizeof(double));
    double *calmar_vals = (double*)malloc(n_boot * sizeof(double));
    if (!sharpe_vals || !sortino_vals || !calmar_vals) {
        free(sharpe_vals); free(sortino_vals); free(calmar_vals);
        return result;
    }
    
    for (size_t b = 0; b < n_boot; b++) {
        size_t s = seed + b;
        sharpe_vals[b] = bootstrap_metric(returns, equity, n, s, 0);
        sortino_vals[b] = bootstrap_metric(returns, equity, n, s, 1);
        calmar_vals[b] = bootstrap_metric(returns, equity, n, s, 2);
    }
    
    result.sharpe = compute_ci(sharpe_vals, n_boot, alpha);
    result.sortino = compute_ci(sortino_vals, n_boot, alpha);
    result.calmar = compute_ci(calmar_vals, n_boot, alpha);
    
    free(sharpe_vals);
    free(sortino_vals);
    free(calmar_vals);
    return result;
}
