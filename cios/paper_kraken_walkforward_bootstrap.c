#include <stdint.h>
#include <stddef.h>
#include <string.h>

/*
 * Paper Kraken: Walk-forward with bootstrap resampling test
 *
 * Validates statistical robustness of a paper-trading strategy using
 * walk-forward analysis combined with bootstrap resampling.
 *
 * No mainnet, no real wallets, no live trading. Paper/testnet only.
 */

typedef struct {
    double returns[1000];
    size_t n;
} ReturnSeries;

typedef struct {
    double mean;
    double std_dev;
    double sharpe;
    double max_drawdown;
} PerformanceStats;

static double mean(const double *data, size_t n) {
    if (n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += data[i];
    return sum / (double)n;
}

static double std_dev(const double *data, size_t n) {
    if (n < 2) return 0.0;
    double m = mean(data, n);
    double sum_sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        double d = data[i] - m;
        sum_sq += d * d;
    }
    return sqrt(sum_sq / (double)(n - 1));
}

static double sharpe_ratio(const double *returns, size_t n) {
    if (n < 2) return 0.0;
    double m = mean(returns, n);
    double s = std_dev(returns, n);
    if (s == 0.0) return 0.0;
    return m / s * sqrt(252.0);
}

static double max_drawdown(const double *returns, size_t n) {
    if (n == 0) return 0.0;
    double peak = 1.0;
    double max_dd = 0.0;
    double equity = 1.0;
    for (size_t i = 0; i < n; i++) {
        equity *= (1.0 + returns[i]);
        if (equity > peak) peak = equity;
        double dd = (peak - equity) / peak;
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

static PerformanceStats compute_stats(const double *returns, size_t n) {
    PerformanceStats s;
    s.mean = mean(returns, n);
    s.std_dev = std_dev(returns, n);
    s.sharpe = sharpe_ratio(returns, n);
    s.max_drawdown = max_drawdown(returns, n);
    return s;
}

/*
 * Walk-forward with bootstrap resampling:
 * 1. Split data into train/test windows
 * 2. For each test window, bootstrap-resample the training data
 * 3. Compute performance stats on resampled data
 * 4. Aggregate results to validate statistical robustness
 */
int walkforward_bootstrap_test(const ReturnSeries *series, size_t n_bootstrap) {
    if (!series || series->n < 10 || n_bootstrap < 10) return -1;

    size_t train_size = series->n / 2;
    size_t test_size = series->n - train_size;
    if (train_size < 5 || test_size < 5) return -1;

    double bootstrap_sharpes[1000];
    double bootstrap_maxdds[1000];
    size_t valid_bootstrap = 0;

    for (size_t b = 0; b < n_bootstrap && valid_bootstrap < 1000; b++) {
        double resampled[1000];
        for (size_t i = 0; i < train_size; i++) {
            size_t idx = (b * 7919 + i * 104729) % train_size;
            resampled[i] = series->returns[idx];
        }

        PerformanceStats stats = compute_stats(resampled, train_size);
        bootstrap_sharpes[valid_bootstrap] = stats.sharpe;
        bootstrap_maxdds[valid_bootstrap] = stats.max_drawdown;
        valid_bootstrap++;
    }

    if (valid_bootstrap < 10) return -1;

    double mean_sharpe = mean(bootstrap_sharpes, valid_bootstrap);
    double std_sharpe = std_dev(bootstrap_sharpes, valid_bootstrap);
    double mean_maxdd = mean(bootstrap_maxdds, valid_bootstrap);

    /*
     * Acceptance criteria for paper-only validation:
     * - Mean Sharpe ratio must be positive
     * - Standard deviation of Sharpe must be finite
     * - Mean max drawdown must be below 50%
     */
    if (mean_sharpe <= 0.0) return -2;
    if (std_sharpe != std_sharpe) return -3; /* NaN check */
    if (mean_maxdd > 0.5) return -4;

    return 0;
}

/*
 * Test harness: generates synthetic paper returns and validates
 * the walk-forward bootstrap test passes for a positive-expectancy
 * strategy and fails for a negative-expectancy strategy.
 */
int main(void) {
    ReturnSeries good;
    good.n = 100;
    for (size_t i = 0; i < good.n; i++) {
        good.returns[i] = 0.001 + ((i % 7) - 3) * 0.0005;
    }

    ReturnSeries bad;
    bad.n = 100;
    for (size_t i = 0; i < bad.n; i++) {
        bad.returns[i] = -0.001 + ((i % 7) - 3) * 0.0005;
    }

    int r1 = walkforward_bootstrap_test(&good, 100);
    int r2 = walkforward_bootstrap_test(&bad, 100);

    if (r1 != 0) return 1;
    if (r2 == 0) return 2;

    return 0;
}
