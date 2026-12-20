/* SPDX-License-Identifier: MIT
 * RSI Divergence Detector
 *
 * Simple detection of bullish or bearish divergence between price and RSI.
 * Returns:
 *   1  - bullish divergence (price lower low, RSI higher low)
 *  -1  - bearish divergence (price higher high, RSI lower high)
 *   0  - no divergence detected
 *
 * The algorithm is intentionally lightweight for back‑testing purposes.
 * It examines the most recent two price points and their RSI values.
 * More sophisticated detection can be built on top of this foundation.
 */

#include <stddef.h>

/* Detect RSI divergence.
 *
 * @param price   Array of price samples (most recent last).
 * @param rsi     Array of RSI samples (same length as price).
 * @param len     Number of samples in the arrays (must be >= 2).
 * @return        1 for bullish, -1 for bearish, 0 for none.
 */
int detect_rsi_divergence(const float *price, const float *rsi, size_t len)
{
    if (len < 2 || !price || !rsi)
        return 0;

    /* Examine the last two points: index len-2 (previous) and len-1 (current). */
    const float prev_price = price[len - 2];
    const float cur_price  = price[len - 1];
    const float prev_rsi   = rsi[len - 2];
    const float cur_rsi    = rsi[len - 1];

    /* Bullish divergence: price makes a lower low while RSI makes a higher low. */
    if (cur_price < prev_price && cur_rsi > prev_rsi)
        return 1;\n+\n+    /* Bearish divergence: price makes a higher high while RSI makes a lower high. */
    if (cur_price > prev_price && cur_rsi < prev_rsi)
        return -1;\n+\n+    return 0;
}

/* Export symbol for the kernel build (if needed). */
__attribute__((visibility(\"default\"))) int rsi_divergence_detect(const float *price, const float *rsi, size_t len)
{
    return detect_rsi_divergence(price, rsi, len);
}

