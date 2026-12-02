// ## Multi‑timeframe signal aggregation for paper krakenbot
// This file provides a freestanding C11 implementation to combine
// daily and 4‑hour signals in backtests. No external libraries,
// no libc, and no network calls are used. The code is intended for
// paper or testnet only.
//
// Signal values: -1 = bearish, 0 = neutral, 1 = bullish.
// The aggregation rule is simple:
//   * If both signals are equal, return that value.
//   * If they differ, return 0 (neutral) to avoid conflicting trades.
//   * If any input is out of range, the function returns 0.
//
// The function operates on fixed‑size arrays defined by the caller.
// It returns the aggregated signal for the most recent index.

typedef int signal_t;

// Aggregate signals from two timeframes.
// Parameters:
//   daily   - pointer to array of daily signals
//   four_h  - pointer to array of 4‑hour signals
//   len     - length of the arrays (must be equal and >0)
//   idx     - index of the most recent element (0‑based)
// Returns:
//   Aggregated signal according to the rule above.
static inline signal_t aggregate_signal(const signal_t *daily,
                                         const signal_t *four_h,
                                         unsigned len,
                                         unsigned idx)
{
    // Basic bounds check; in freestanding we cannot abort,
    // so we return neutral on error.
    if (!daily || !four_h || len == 0 || idx >= len) {
        return 0;
    }

    signal_t d = daily[idx];
    signal_t f = four_h[idx];

    // Validate signal range.
    if (d < -1 || d > 1 || f < -1 || f > 1) {
        return 0;
    }

    // If both agree, use that signal.
    if (d == f) {
        return d;
    }

    // Conflict: return neutral.
    return 0;
}

// Example
