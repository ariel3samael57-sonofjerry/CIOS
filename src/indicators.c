/* SPDX-License-Identifier: MIT */
/* Indicator library for paper trading strategies.
 * Implements Relative Strength Index (RSI) and Moving Average Convergence
 * Divergence (MACD) without reliance on libc. All calculations use double
 * precision arithmetic and standard C11 types only.
 */

#include <stddef.h>

/* Compute Exponential Moving Average (EMA) for a series.
 * prices: input price series of length 'len'.
 * period: EMA period (must be >=1).
 * out:   output EMA series of same length; first (period-1) entries are set to 0.
 */
static void ema(const double *prices, size_t len, size_t period, double *out)
{
    if (period == 0 || len == 0) return;
    double multiplier = 2.0 / ((double)period + 1.0);
    size_t i;
    double sum = 0.0;
    for (i = 0; i < period && i < len; ++i) {
        sum += prices[i];
        out[i] = 0.0; /* undefined until enough data */
    }
    if (i == 0) return;
    double prev_ema = sum / (double)period;
    out[period - 1] = prev_ema;
    for (; i < len; ++i) {
        prev_ema = (prices[i] - prev_ema) * multiplier + prev_ema;
        out[i] = prev_ema;
    }
}

/* Compute Relative Strength Index (RSI).
 * prices: input price series of length 'len'.
 * period: look‑back period for RSI (commonly 14).
 * out:    output RSI series; first (period) entries are set to 0.
 */
void compute_rsi(const double *prices, size_t len, size_t period, double *out)
{
    if (period == 0 || len <= period) {
        size_t i;
        for (i = 0; i < len; ++i) out[i] = 0.0;
        return;
    }

    double gain_sum = 0.0, loss_sum = 0.0;
    size_t i;
    for (i = 1; i <= period; ++i) {
        double change = prices[i] - prices[i - 1];
        if (change > 0) gain_sum += change;
        else loss_sum -= change; /* loss is positive */
    }
    double avg_gain = gain_sum / (double)period;
    double avg_loss = loss_sum / (double)period;

    /* First RSI value (at index period) */
    double rs = (avg_loss == 0.0) ? 0.0 : (avg_gain / avg_loss);
    out[period] = (avg_loss == 0.0) ? 100.0 : (100.0 - (100.0 / (1.0 + rs)));

    /* Fill preceding entries with 0 */
    for (i = 0; i < period; ++i) out[i] = 0.0;

    /* Subsequent values */
    for (i = period + 1; i < len; ++i) {
        double change = prices[i] - prices[i - 1];
        double gain = (change > 0) ? change : 0.0;
        double loss = (change < 0) ? -change : 0.0;
        avg_gain = ((avg_gain * (period - 1)) + gain) / (double)period;
        avg_loss = ((avg_loss * (period - 1)) + loss) / (double)period;
        rs = (avg_loss == 0.0) ? 0.0 : (avg_gain / avg_loss);
        out[i] = (avg_loss == 0.0) ? 100.0 : (100.0 - (100.0 / (1.0 + rs)));
    }
}

/* Compute MACD and Signal line.
 * prices: input price series of length 'len'.
 * fast_period: EMA period for the fast line (e.g., 12).
 * slow_period: EMA period for the slow line (e.g., 26).
 * signal_period: EMA period for the signal line (e.g., 9).
 * out_macd:   output MACD line (fast EMA - slow EMA); length 'len'.
 * out_signal: output Signal line (EMA of MACD); length 'len'.
 * Both output arrays have undefined values for indices where insufficient data
 * exists; they are set to 0.0 for those positions.
 */
void compute_macd(const double *
