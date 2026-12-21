/* SPDX-License-Identifier: MIT
 * Stochastic Oscillator implementation for CIOS paper-evolve indicator library.
 * Computes the %K line: 100 * (Close - LowestLow) / (HighestHigh - LowestLow)
 * over a rolling window of `period` samples.
 * No external dependencies; suitable for freestanding C11 environments.
 */

#include <stddef.h>

/* Compute the stochastic %K values.
 * Parameters:
 *   high   - array of high prices, length n
 *   low    - array of low prices, length n
 *   close  - array of close prices, length n
 *   n      - number of price points (must be >= period)
 *   period - look‑back window size (must be > 0)
 *   k_out  - output array of length n; values before `period-1` are set to 0.0
 *
 * The function does not perform bounds checking beyond the minimal
 * requirement that n >= period. It is the caller's responsibility to ensure
 * valid input. All arithmetic is performed in double precision.
 */
void stochastic_oscillator(const double *high,
                           const double *low,
                           const double *close,
                           size_t n,
                           size_t period,
                           double *k_out)
{
    if (period == 0 || n < period) {
        /* Invalid parameters: zero the output and return. */
        for (size_t i = 0; i < n; ++i) {
            k_out[i] = 0.0;
        }
        return;
    }

    /* Initialize first (period-1) outputs to 0.0 as they lack a full window. */
    for (size_t i = 0; i < period - 1; ++i) {
        k_out[i] = 0.0;
    }

    /* Rolling window computation. */
    for (size_t i = period - 1; i < n; ++i) {
        double highest_high = high[i - period + 1];
        double lowest_low   = low[i - period + 1];

        /* Find highest high and lowest low in the window. */
        for (size_t j = i - period + 2; j <= i; ++j) {
            if (high[j] > highest_high) {
                highest_high = high[j];
            }
            if (low[j] < lowest_low) {
                lowest_low = low[j];
            }
        }\n+\n+        double denominator = highest_high - lowest_low;\n+        if (denominator == 0.0) {\n+            k_out[i] = 0.0; /* Avoid division by zero; define as 0. */\n+        } else {\n+            k_out[i] = 100.0 * (close[i] - lowest_low) / denominator;\n+        }\n+    }\n+}

