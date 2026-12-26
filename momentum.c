/* momentum.c - Simple RSI and MACD calculations for walk-forward analysis
 *
 * This file provides minimal, self-contained implementations of the
 * Relative Strength Index (RSI) and Moving Average Convergence Divergence
 * (MACD) indicators, together with a helper that validates that both
 * indicators agree over a rolling window.  The code is written in freestanding
 * C11 and does not depend on any libc facilities, making it suitable for the
 * CIOS kernel environment.
 *
 * Functions:
 *   int rsi(const double *prices, size_t len, size_t period,
 *           double *out_rsi);
 *   int macd(const double *prices, size_t len,
 *            size_t fast, size_t slow, size_t signal,
 *            double *out_macd, double *out_signal);
 *   int validate_momentum(const double *prices, size_t len,
 *                         size_t rsi_period,
 *                         size_t macd_fast, size_t macd_slow,
 *                         size_t macd_signal,
 *                         size_t roll_period,
 *                         int *out_valid);
 *
 * All functions return 0 on success, non-zero on error (e.g. insufficient data).
 */

#include <stddef.h>

/* Simple exponential moving average.  `alpha` = 2/(period+1). */
static void ema(const double *src, size_t len, size_t period, double *dst)
{
    if (len == 0 || period == 0) return;
    double alpha = 2.0 / ((double)period + 1.0);
    double prev = src[0];
    dst[0] = prev;
    for (size_t i = 1; i < len; ++i) {
        prev = alpha * src[i] + (1.0 - alpha) * prev;
        dst[i] = prev;
    }
}

/* Relative Strength Index */
int rsi(const double *prices, size_t len, size_t period, double *out_rsi)
{
    if (len < period + 1) return -1;
    double gain = 0.0, loss = 0.0;
    for (size_t i = 1; i <= period; ++i) {
        double diff = prices[i] - prices[i - 1];
        if (diff > 0) gain += diff; else loss -= diff;
    }
    double avg_gain = gain / (double)period;
    double avg_loss = loss / (double)period;
    for (size_t i = period + 1; i < len; ++i) {
        double diff = prices[i] - prices[i - 1];
        double cur_gain = diff > 0 ? diff : 0.0;
        double cur_loss = diff < 0 ? -diff : 0.0;
        avg_gain = (avg_gain * (period - 1) + cur_gain) / (double)period;
        avg_loss = (avg_loss * (period - 1) + cur_loss) / (double)period;
        double rs = avg_loss == 0.0 ? 0.0 : avg_gain / avg_loss;
        out_rsi[i] = avg_loss == 0.0 ? 100.0 : 100.0 - (100.0 / (1.0 + rs));
    }
    /* Fill initial entries with 0 to indicate unavailable */
    for (size_t i = 0; i <= period; ++i) out_rsi[i] = 0.0;
    return 0;
}

/* MACD: returns MACD line and signal line arrays (same length as input). */
int macd(const double *prices, size_t len,
         size_t fast, size_t slow, size_t signal,
         double *out_macd, double *out_signal)
{
    if (len == 0 || fast == 0 || slow == 0 || signal == 0) return -1;
    if (fast >= len || slow >= len) return -1;
    double *fast_ema = (double *)__builtin_alloca(sizeof(double) * len);
    double *slow_ema = (double *)__builtin_alloca(sizeof(double) * len);
    ema(prices, len, fast, fast_ema);
    ema(prices, len, slow, slow_ema);
    for (size_t i = 0; i < len; ++i) {
        out_macd[i] = fast_ema[i] - slow_ema[i];
    }
    ema(out_macd, len, signal, out_signal);
    return 0;
}

/* Validate that RSI and MACD agree over a rolling window.
 * Agreement is defined as:
 *   - RSI below 30 (oversold) AND MACD line > signal line (bullish)
 *   - RSI above 70 (overbought) AND MACD line < signal line (bearish)
 * The function sets *out_valid to 1 if agreement holds for every index
 * in the last `roll_period` entries, 0 otherwise.
 */
int validate_momentum(const double *prices, size_t len,
                      size_t rsi_period,
                      size_t macd_fast, size_t macd_slow,
                      size_t macd_signal,
                      size_t roll_period,
                      int *out_valid)
{
    if (len == 0 || roll_period == 0 || roll_period > len) return -1;
    if (rsi_period == 0 || macd_fast == 0 || macd_slow == 0 || macd_signal == 0) return -1;

    double *rsi_arr = (double *)__builtin_alloca(sizeof(double) * len);
    double *macd_arr = (double *)__builtin_alloca(sizeof(double) * len);
    double *signal_arr = (double *)__builtin_alloca(sizeof(double) * len);

    if (rsi(prices, len, rsi_period, rsi_arr) != 0) return -1;
    if (macd(prices, len, macd_fast, macd_slow, macd_signal, macd_arr, signal_arr) != 0) return -1;

    size_t start = len - roll_period;
    *out_valid = 1;
    for (size_t i = start; i < len; ++i) {
        int agree = 0;
        if (rsi_arr[i] < 30.0 && macd_arr[i] > signal_arr[i]) {
            agree = 1;
        } else if (rsi_arr[i] > 70.0 && macd_arr[i] < signal_arr[i]) {
            agree = 1;
        }
        if (!agree) {
            *out_valid = 0;
            break;
        }
    }
    return 0;
}
/* SPDX-License-Identifier: MIT */
/* Cross-asset momentum indicator for paper strategy.
 *
 * Compute the momentum of a basket of assets over a given look‑back period.
 * The price data is expected to be stored in a flat array where each asset's
 * samples are contiguous, newest sample first. For asset j (0‑based) the price
 * at offset k (0 ≤ k ≤ period) is at:
 *
 *     prices[j * (period + 1) + k]
 *
 * basket_weights must contain n entries that sum to 1.0 (no validation is
 * performed to keep the kernel freestanding). The function returns the
 * relative change of the weighted basket price between the current sample
 * (k = 0) and the sample period steps ago (k = period). If the past weighted
 * price is zero the function returns 0.0 to avoid division by zero.
 *
 * This implementation uses only plain C11 and does not depend on any libc
 * facilities, making it suitable for the freestanding kernel target.
 */

double cross_asset_momentum(const double *prices,
                            const double *basket_weights,
                            unsigned long n,
                            unsigned long period)
{
    double cur = 0.0;
    double past = 0.0;
    unsigned long i;

    /* Guard against zero period which would cause division by zero. */
    if (period == 0 || n == 0) {
        return 0.0;
    }

    for (i = 0; i < n; ++i) {
        double w = basket_weights[i];
        const double *p = prices + i * (period + 1);
        cur  += w * p[0];
        past += w * p[period];
    }

    if (past == 0.0) {
        return 0.0;
    }

    return (cur - past) / past;
}
/* End of cross_asset_momentum */
