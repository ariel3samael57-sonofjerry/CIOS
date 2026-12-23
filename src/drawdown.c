/* SPDX-License-Identifier: MIT
 * Maximum drawdown duration metric implementation.
 * Freestanding C11, no libc dependencies.
 */

/* Compute the maximum drawdown duration (in number of samples) for a
 * series of price values. The duration is measured from the peak
 * (highest price seen so far) to the trough (lowest price before a new
 * peak is reached). If the series never declines, the duration is 0.
 *
 * Parameters:
 *   prices - pointer to an array of signed 64‑bit price values.
 *   n      - number of elements in the array.
 *
 * Returns:
 *   The maximum drawdown duration as an unsigned 64‑bit integer.
 */
uint64_t max_drawdown_duration(const int64_t *prices, size_t n)
{
    if (prices == (const int64_t *)0 || n == 0)
        return 0;

    int64_t peak = prices[0];
    size_t peak_idx = 0;
    uint64_t max_duration = 0;

    for (size_t i = 1; i < n; ++i) {
        int64_t price = prices[i];

        if (price > peak) {
            /* New peak resets the drawdown tracking */
            peak = price;
            peak_idx = i;
        } else {
            /* Current drawdown duration from the last peak */
            uint64_t duration = i - peak_idx;
            if (duration > max_duration)
                max_duration = duration;
        }
    }

    return max_duration;
}
 
/* Export symbol for external linkage in freestanding environments */
__attribute__((visibility("default")))
uint64_t max_drawdown_duration(const int64_t *prices, size_t n);
