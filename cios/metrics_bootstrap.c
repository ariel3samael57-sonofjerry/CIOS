#include <stdint.h>
#include <stddef.h>
#include <math.h>

typedef struct {
    double mean;
    double std;
    double sharpe;
    double sortino;
    double calmar;
} Metrics;

typedef struct {
    double lower;
    double upper;
} Interval;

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

static double downside_dev(const double *x, size_t n) {
    if (n < 2) return 0.0;
    double s = 0.0;
    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        if (x[i] < 0.0) {
            s += x[i] * x[i];
            count++;
        }
    }
    if (count == 0) return 0.0;
    return sqrt(s / (double)count);
}

static double max_drawdown(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double mdd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = (peak - equity[i]) / peak;
        if (dd > mdd) mdd = dd;
    }
    return mdd;
}

static void compute_metrics(const double *returns, const double *equity, size_t n, Metrics *out) {
    out->mean = mean(returns, n);
    out->std = stddev(returns, n);
    out->sharpe = (out->std > 0.0) ? (out->mean / out->std) * sqrt(252.0) : 0.0;
    double dd = downside_dev(returns, n);
    out->sortino = (dd > 0.0) ? (out->mean / dd) * sqrt(252.0) : 0.0;
    double mdd = max_drawdown(equity, n);
    out->calmar = (mdd > 0.0) ? (out->mean * 252.0) / mdd : 0.0;
}

static void bootstrap_sample(const double *returns, size_t n, double *sample, uint64_t seed) {
    for (size_t i = 0; i < n; i++) {
        uint64_t r = (seed * 6364136223846793005ULL + 1442695040888963407ULL) & 0xFFFFFFFFULL;
        size_t idx = r % n;
        sample[i] = returns[idx];
        seed = (seed * 6364136223846793005ULL + 1442695040888963407ULL);
    }
}

static double percentile(const double *arr, size_t n, double p) {
    if (n == 0) return 0.0;
    double idx = p * (double)(n - 1);
    size_t lo = (size_t)idx;
    size_t hi = (lo + 1 < n) ? lo + 1 : lo;
    double frac = idx - (double)lo;
    return arr[lo] * (1.0 - frac) + arr[hi] * frac;
}

void bootstrap_ci(const double *returns, const double *equity, size_t n,
                  int n_boot, double alpha, Interval *sharpe_ci, Interval *sortino_ci, Interval *calmar_ci) {
    if (n < 2 || n_boot < 2) {
        sharpe_ci->lower = sharpe_ci->upper = 0.0;
        sortino_ci->lower = sortino_ci->upper = 0.0;
        calmar_ci->lower = calmar_ci->upper = 0.0;
        return;
    }

    double *sharpe_samples = (double*)__builtin_alloca(n_boot * sizeof(double));
    double *sortino_samples = (double*)__builtin_alloca(n_boot * sizeof(double));
    double *calmar_samples = (double*)__builtin_alloca(n_boot * sizeof(double));
    double *boot_returns = (double*)__builtin_alloca(n * sizeof(double));
    double *boot_equity = (double*)__builtin_alloca(n * sizeof(double));

    for (int b = 0; b < n_boot; b++) {
        uint64_t seed = (uint64_t)(b + 1) * 0x9E3779B97F4A7C15ULL;
        bootstrap_sample(returns, n, boot_returns, seed);
        
        boot_equity[0] = 1.0;
        for (size_t i = 1; i < n; i++) {
            boot_equity[i] = boot_equity[i-1] * (1.0 + boot_returns[i]);
        }

        Metrics m;
        compute_metrics(boot_returns, boot_equity, n, &m);
        sharpe_samples[b] = m.sharpe;
        sortino_samples[b] = m.sortino;
        calmar_samples[b] = m.calmar;
    }

    for (int b = 0; b < n_boot - 1; b++) {
        for (int j = b + 1; j < n_boot; j++) {
            if (sharpe_samples[j] < sharpe_samples[b]) {
                double t = sharpe_samples[b]; sharpe_samples[b] = sharpe_samples[j]; sharpe_samples[j] = t;
            }
            if (sortino_samples[j] < sortino_samples[b]) {
                double t = sortino_samples[b]; sortino_samples[b] = sortino_samples[j]; sortino_samples[j] = t;
            }
            if (calmar_samples[j] < calmar_samples[b]) {
                double t = calmar_samples[b]; calmar_samples[b] = calmar_samples[j]; calmar_samples[j] = t;
            }
        }
    }

    double lower_p = alpha / 2.0;
    double upper_p = 1.0 - alpha / 2.0;

    sharpe_ci->lower = percentile(sharpe_samples, n_boot, lower_p);
    sharpe_ci->upper = percentile(sharpe_samples, n_boot, upper_p);
    sortino_ci->lower = percentile(sortino_samples, n_boot, lower_p);
    sortino_ci->upper = percentile(sortino_samples, n_boot, upper_p);
    calmar_ci->lower = percentile(calmar_samples, n_boot, lower_p);
    calmar_ci->upper = percentile(calmar_samples, n_boot, upper_p);
}
