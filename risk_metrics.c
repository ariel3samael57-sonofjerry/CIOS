/* SPDX-License-Identifier: MIT
 * Tail risk metrics for paper portfolio.
 * Implements Value at Risk (VaR) and Expected Shortfall (ES).
 * Freestanding C11, no libc dependencies.
 */

#include <stddef.h>

/* Simple insertion sort in ascending order. */
static void sort_asc(double *arr, size_t n)
{
    for (size_t i = 1; i < n; ++i) {
        double key = arr[i];
        size_t j = i;
        while (j > 0 && arr[j - 1] > key) {
            arr[j] = arr[j - 1];
            --j;
        }
        arr[j] = key;
    }
}

/* Calculate Value at Risk at given confidence level (e.g., 0.95).
 * Returns a positive loss amount. If returns array is empty, returns 0.
 */
double calculate_var(double *returns, size_t n, double confidence)
{
    if (n == 0 || confidence <= 0.0 || confidence >= 1.0)
        return 0.0;

    /* Sort returns ascending (most negative first). */
    sort_asc(returns, n);

    /* Index of the (1 - confidence) quantile. */
    size_t idx = (size_t)((1.0 - confidence) * n);
    if (idx >= n)
        idx = n - 1;

    double var = -returns[idx];
    return var > 0.0 ? var : 0.0;
}

/* Calculate Expected Shortfall (Conditional VaR) at given confidence level.
 * Returns a positive loss amount. If returns array is empty, returns 0.
 */
double calculate_es(double *returns, size_t n, double confidence)
{
    if (n == 0 || confidence <= 0.0 || confidence >= 1.0)
        return 0.0;

    sort_asc(returns, n);

    size_t tail_start = (size_t)((1.0 - confidence) * n);
    if (tail_start >= n)
        tail_start = n - 1;

    double sum = 0.0;
    size_t count = 0;
    for (size_t i = 0; i <= tail_start; ++i) {
        double loss = -returns[i];
        if (loss > 0.0) {
            sum += loss;
            ++count;
        }
    }
    if (count == 0)
        return 0.0;
    return sum / (double)count;
}
/* End of risk_metrics.c */
