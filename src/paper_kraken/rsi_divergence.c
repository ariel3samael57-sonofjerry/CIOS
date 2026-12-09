/* RSI Divergence Scanner
 * Implements a simple walk‑forward candidate detector using rolling windows.
 * No external dependencies; suitable for freestanding C11 environments.
 */

#include <stddef.h>

/* out_signals[i] =  1 : bullish divergence detected ending at i
 * out_signals[i] = -1 : bearish divergence detected ending at i
 * out_signals[i] =  0 : no divergence
 *
 * A bullish divergence is identified when within the last `window` samples:
 *   - price makes a lower low (price[i] < price[j]) for some j < i
 *   - RSI makes a higher low (rsi[i] > rsi[j]) for the same j
 * A bearish divergence is the opposite.
 *
 * Parameters:
 *   prices      - array of price values
 *   rsi         - array of RSI values (same length as prices)
 *   len         - total number of samples
 *   window      - size of the rolling window (must be >=2)
 *   out_signals - pre‑allocated array of length `len`
 */
void rsi_divergence_scan(const float *prices,
                         const float *rsi,
                         size_t len,
                         size_t window,
                         int *out_signals)
{
    size_t i, j;
    if (window < 2) {
        for (i = 0; i < len; ++i) out_signals[i] = 0;
        return;
    }
    for (i = 0; i < len; ++i) {
        out_signals[i] = 0;
        if (i < window) continue;
        for (j = i - window + 1; j < i; ++j) {
            if (prices[i] < prices[j] && rsi[i] > rsi[j]) {
                out_signals[i] = 1; /* bullish */
                break;
            }
            if (prices[i] > prices[j] && rsi[i] < rsi[j]) {
                out_signals[i] = -1; /* bearish */
                break;
            }
        }
    }
}

