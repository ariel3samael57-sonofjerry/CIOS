/* Keltner Channel indicator (stub implementation)
 * Computes a simple moving average (SMA) of the close price as the middle line.
 * Upper = middle + multiplier, Lower = middle - multiplier.
 * This is a placeholder; a full implementation would use EMA and ATR.
 *
 * Parameters:
 *   close   - array of closing prices
 *   high    - array of high prices (unused in stub)
 *   low     - array of low prices (unused in stub)
 *   len     - number of price points
 *   period  - lookback period for SMA
 *   mult    - multiplier for channel width
 *   out_upper, out_middle, out_lower - output buffers (size >= len)
 */
void keltner(const double *close,
             const double *high,
             const double *low,
             size_t len,
             size_t period,
             double mult,
             double *out_upper,
             double *out_middle,
             double *out_lower)
{
    double sum = 0.0;
    size_t i;

    for (i = 0; i < len; ++i) {
        sum += close[i];
        if (i >= period) {
            sum -= close[i - period];
        }
        if (i + 1 >= period) {
            double sma = sum / (double)period;
            out_middle[i] = sma;
            out_upper[i] = sma + mult;
            out_lower[i] = sma - mult;
        } else {
            out_middle[i] = 0.0;
            out_upper[i] = 0.0;
            out_lower[i] = 0.0;
        }
    }
}
