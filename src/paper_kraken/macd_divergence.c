/* SPDX-License-Identifier: MIT */
/* MACD Histogram Divergence Detector
 *
 * This module provides a simple function to detect divergence in a MACD
 * histogram series. The detection is based on the linear regression slope
 * of the histogram values: a positive slope indicates a bullish divergence,
 * a negative slope indicates a bearish divergence, and a near‑zero slope
 * indicates no clear divergence.
 *
 * The implementation is deliberately lightweight and does not depend on any
 * external libraries, making it suitable for the freestanding C11 kernel.
 */

#include <stddef.h>

/* Detect MACD histogram divergence.
 *
 * Parameters
 *   hist - pointer to an array of histogram values
 *   len  - number of elements in the array
 *
 * Returns
 *   1  - bullish divergence (histogram trending upward)
 *  -1  - bearish divergence (histogram trending downward)
 *   0  - no clear divergence (slope near zero or insufficient data)
 */
int macd_histogram_divergence(const double *hist, size_t len)
{
    if (len < 2 || hist == NULL) {
        return 0;
    }

    double sumx = 0.0;
    double sumy = 0.0;
    double sumxy = 0.0;
    double sumxx = 0.0;

    for (size_t i = 0; i < len; ++i) {
        double x = (double)i;
        double y = hist[i];
        sumx  += x;
        sumy  += y;
        sumxy += x * y;
        sumxx += x * x;
    }

    double denom = (double)len * sumxx - sumx * sumx;
    if (denom == 0.0) {
        return 0;
    }

    double slope = ((double)len * sumxy - sumx * sumy) / denom;
    const double epsilon = 1e-6;

    if (slope > epsilon) {
        return 1;
    }
    if (slope < -epsilon) {
        return -1;
    }
    return 0;
}
```
