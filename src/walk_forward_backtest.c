// Simple walk‑forward backtest for a dual‑timeframe strategy.
// Uses a fast SMA of length 5 and a slow SMA of length 20.
// For each walk‑forward segment we train on the preceding 100 samples
// and then test on the next 20 samples.  When the fast SMA exceeds the
// slow SMA we take a long position for the duration of the test segment.
// Returns the cumulative profit (price change) over all test segments.

#include <stddef.h>

double walk_forward_backtest(const double *prices, size_t n) {
    if (n < 120) return 0.0; // need at least one train+test window

    const size_t train_len = 100;
    const size_t test_len = 20;
    const size_t fast_window = 5;
    const size_t slow_window = 20;

    double profit = 0.0;

    // Helper to compute SMA over a window ending at idx (exclusive)
    auto sma = [&](size_t idx, size_t window) -> double {
        double sum = 0.0;
        for (size_t i = idx - window; i < idx; ++i) {
            sum += prices[i];
        }
        return sum / (double)window;
    };

    for (size_t start = train_len; start + test_len <= n; start += test_len) {
        if (start < fast_window || start < slow_window) continue;

        double fast_sma = sma(start, fast_window);
        double slow_sma = sma(start, slow_window);
        int long_position = (fast_sma > slow_sma);

        // Accumulate profit over test segment
        for (size_t i = start; i + 1 < start + test_len; ++i) {
            if (long_position) {
                profit += prices[i + 1] - prices[i];
            }
        }
    }

    return profit;
}
