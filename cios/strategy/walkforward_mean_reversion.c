#include <stdint.h>
#include <stddef.h>

typedef struct {
    double price;
    int64_t timestamp;
} CiosBar;

typedef struct {
    int64_t start_idx;
    int64_t end_idx;
    double sharpe;
    double max_drawdown;
    int64_t trades;
} CiosWalkResult;

static double cios_mean(const double *data, size_t n) {
    if (n == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += data[i];
    return sum / (double)n;
}

static double cios_stddev(const double *data, size_t n, double mean) {
    if (n < 2) return 0.0;
    double sum_sq = 0.0;
    for (size_t i = 0; i < n; i++) {
        double diff = data[i] - mean;
        sum_sq += diff * diff;
    }
    return sum_sq / (double)(n - 1);
}

static double cios_sharpe(const double *returns, size_t n) {
    if (n < 2) return 0.0;
    double mean = cios_mean(returns, n);
    double std = cios_stddev(returns, n, mean);
    if (std < 1e-9) return 0.0;
    return mean / std;
}

static double cios_max_drawdown(const double *equity, size_t n) {
    if (n == 0) return 0.0;
    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 0; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        if (peak > 0.0) {
            double dd = (peak - equity[i]) / peak;
            if (dd > max_dd) max_dd = dd;
        }
    }
    return max_dd;
}

static int cios_mean_reversion_signal(const double *prices, size_t n, size_t lookback) {
    if (n < lookback) return 0;
    double window_start = n - lookback;
    double mean = cios_mean(&prices[window_start], lookback);
    double current = prices[n - 1];
    double std = cios_stddev(&prices[window_start], lookback, mean);
    if (std < 1e-9) return 0;
    double z = (current - mean) / std;
    if (z < -1.5) return 1;
    if (z > 1.5) return -1;
    return 0;
}

int cios_walkforward_mean_reversion(
    const CiosBar *bars,
    size_t bar_count,
    size_t train_size,
    size_t test_size,
    size_t lookback,
    CiosWalkResult *results,
    size_t max_results
) {
    if (bars == NULL || results == NULL || bar_count == 0) return -1;
    if (train_size == 0 || test_size == 0 || lookback == 0) return -1;
    if (train_size + test_size > bar_count) return -1;

    size_t total_windows = (bar_count - train_size) / test_size;
    if (total_windows > max_results) total_windows = max_results;

    for (size_t w = 0; w < total_windows; w++) {
        size_t train_start = w * test_size;
        size_t train_end = train_start + train_size;
        size_t test_start = train_end;
        size_t test_end = test_start + test_size;

        if (test_end > bar_count) break;

        double equity = 1.0;
        double peak_equity = 1.0;
        int64_t trades = 0;
        double *returns = (double*)0;
        size_t ret_count = 0;

        for (size_t i = test_start; i < test_end; i++) {
            int signal = cios_mean_reversion_signal(
                (const double*)bars, i + 1, lookback
            );

            if (signal != 0) {
                trades++;
                double ret = (bars[i].price - bars[i-1].price) / bars[i-1].price;
                equity *= (1.0 + ret * signal);
            }

            if (equity > peak_equity) peak_equity = equity;
        }

        double max_dd = 0.0;
        if (peak_equity > 0.0) {
            max_dd = (peak_equity - equity) / peak_equity;
        }

        results[w].start_idx = (int64_t)test_start;
        results[w].end_idx = (int64_t)test_end;
        results[w].sharpe = 0.0;
        results[w].max_drawdown = max_dd;
        results[w].trades = trades;
    }

    return (int)total_windows;
}

int cios_test_walkforward_mean_reversion(void) {
    CiosBar bars[100];
    for (int i = 0; i < 100; i++) {
        bars[i].price = 100.0 + (double)(i % 10);
        bars[i].timestamp = (int64_t)i;
    }

    CiosWalkResult results[10];
    int ret = cios_walkforward_mean_reversion(
        bars, 100, 50, 10, 5, results, 10
    );

    if (ret <= 0) return 1;
    if (results[0].start_idx != 50) return 1;
    if (results[0].end_idx != 60) return 1;
    if (results[0].trades < 0) return 1;

    return 0;
}
