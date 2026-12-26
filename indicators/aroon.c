/* Aroon Indicator implementation for CIOS kernel.
 * Computes Aroon Up and Aroon Down values as integer percentages (0-100).
 * No external dependencies; suitable for freestanding environments.
 */

#include <stddef.h>
#include <stdint.h>

/* Compute Aroon Up and Down.
 *
 * Parameters:
 *   high   - pointer to array of high prices (int32_t)
 *   low    - pointer to array of low prices (int32_t)
 *   len    - number of elements in the price arrays
 *   period - look‑back period for the indicator (must be >0 and <=len)
 *   out_up - pointer to output array for Aroon Up (int32_t)
 *   out_down - pointer to output array for Aroon Down (int32_t)
 *
 * The function writes 0 for indices where the period window is not
 * fully available (i < period-1). For valid indices it writes the
 * percentage of time since the most recent highest high (Up) and
 * lowest low (Down) within the look‑back window.
 */
void aroon(const int32_t *high,
           const int32_t *low,
           size_t len,
           size_t period,
           int32_t *out_up,
           int32_t *out_down)
{
    size_t i;
    if (period == 0 || period > len) {
        /* Invalid period: fill outputs with 0 and return. */
        for (i = 0; i < len; ++i) {
            out_up[i] = 0;
            out_down[i] = 0;
        }
        return;
    }

    for (i = 0; i < len; ++i) {
        if (i + 1 < period) {
            out_up[i] = 0;
            out_down[i] = 0;
            continue;
        }

        /* Determine the index of the highest high and lowest low
         * within the window [i-period+1, i]. */
        size_t idx_high = i;
        size_t idx_low  = i;
        size_t j;
        for (j = i + 1 - period; j <= i; ++j) {
            if (high[j] > high[idx_high]) {
                idx_high = j;
            }
            if (low[j] < low[idx_low]) {
                idx_low = j;
            }
        }

        /* Compute percentages. Multiplication first to retain precision. */
        out_up[i] = (int32_t)(((period - (i - idx_high)) * 100) / period);
        out_down[i] = (int32_t)(((period - (i - idx_low)) * 100) / period);
    }
}

/* End of aroon.c */
/* paper-only; no mainnet, no secrets */

double aroon_osc(double *hi, double *lo, int p, int i) {
  if (!hi || !lo || p < 2 || i < p) return 0.0;
  int up = 0, dn = 0;
  double max = hi[i], min = lo[i];
  for (int k = 0; k < p; ++k) {
    int j = i - k;
    if (hi[j] > max) { max = hi[j]; up = k; }
    if (lo[j] < min) { min = lo[j]; dn = k; }
  }
  return ((p - up) - (p - dn)) * 100.0 / p;
}

static double aroon_osc(const double *high, const double *low, int n, int period) {
    if (period <= 0 || n < period) return 0.0;
    int since_high = 0, since_low = 0;
    double max_h = high[n-period], min_l = low[n-period];
    for (int i = 1; i < period; ++i) {
        if (high[n-period+i] > max_h) { max_h = high[n-period+i]; since_high = i; }
        if (low[n-period+i] < min_l) { min_l = low[n-period+i]; since_low = i; }
    }
    double up = ((period - 1 - since_high) / (double)period) * 100.0;
    double dn = ((period - 1 - since_low) / (double)period) * 100.0;
    return up - dn;
}
/* paper-only Aroon; freestanding C11 */
static void aroon(double *high, double *low, size_t n, size_t p,
                  double *up, double *dn) {
    if (n < p) return;
    size_t i = n - 1, hu = i, lu = i;
    for (size_t k = i - p + 1; k <= i; ++k) {
        if (high[k] > high[hu]) hu = k;
        if (low[k] < low[lu]) lu = k;
    }
    *up = ((p - (i - hu)) * 100.0) / p;
    *dn = ((p - (i - lu)) * 100.0) / p;
}
