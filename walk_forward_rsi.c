/* Walk-forward optimization for RSI parameters.
 * Implements a simple grid search over RSI period, overbought and oversold thresholds.
 * Evaluates a naive strategy: buy when RSI < oversold, sell when RSI > overbought.
 * Returns the parameters that yield the highest final portfolio value.
 *
 * No external libraries are used; suitable for freestanding C11 environments.
 */

#include <stddef.h>
#include <stdint.h>

/* Compute RSI for a given period.
 * prices: array of price values (must have at least period+1 elements)
 * len:    number of price elements
 * period: RSI lookback period (>=1)
 * rsi_out: output array of length len, where rsi_out[i] is RSI at i (0 for i<period)
 */
static void compute_rsi(const double *prices, size_t len, size_t period, double *rsi_out)
{
    double avg_gain = 0.0, avg_loss = 0.0;
    size_t i;
    for (i = 1; i <= period && i < len; ++i) {
        double change = prices[i] - prices[i-1];
        if (change > 0) avg_gain += change;
        else avg_loss -= change;
    }
    avg_gain /= (double)period;
    avg_loss /= (double)period;
    if (period < len) {
        rsi_out[period] = avg_loss == 0.0 ? 100.0 : 100.0 - (100.0 / (1.0 + avg_gain / avg_loss));
    }
    for (i = period + 1; i < len; ++i) {
        double change = prices[i] - prices[i-1];
        double gain = change > 0 ? change : 0.0;
        double loss = change < 0 ? -change : 0.0;
        avg_gain = (avg_gain * (period - 1) + gain) / (double)period;
        avg_loss = (avg_loss * (period - 1) + loss) / (double)period;
        rsi_out[i] = avg_loss == 0.0 ? 100.0 : 100.0 - (100.0 / (1.0 + avg_gain / avg_loss));
    }
    /* Zero out earlier entries */
    for (i = 0; i < period; ++i) {
        rsi_out[i] = 0.0;
    }
}

/* Evaluate a simple RSI strategy and return final portfolio value.
 * cash_start: initial cash amount.
 * prices: price series.
 * len: length of series.
 * period, overbought, oversold: RSI parameters.
 */
static double evaluate_strategy(double cash_start, const double *prices, size_t len,
                                size_t period, double overbought, double oversold)
{
    double cash = cash_start;
    double position = 0.0; /* number of shares held */
    double *rsi = (double *)0; /* placeholder for stack allocation avoidance */
    /* Allocate temporary RSI buffer on stack (max len assumed reasonable) */
    double rsi_buf[1024];
    if (len > 1024) {
        /* fallback: truncate */
        len = 1024;
    }
    rsi = rsi_buf;
    compute_rsi(prices, len, period, rsi);
    size_t i;
    for (i = period; i < len; ++i) {
        double price = prices[i];
        double r = rsi[i];
        if (position == 0.0 && r > 0.0 && r < oversold) {
            /* buy with all cash */
            position = cash / price;
            cash = 0.0;
        } else if (position > 0.0 && r > overbought) {
            /* sell all */
            cash = position * price;
            position = 0.0;
        }
    }
    /* Liquidate at last price */
    if (position > 0.0) {
        cash = position * prices[len-1];
    }
    return cash;
}

/* Walk-forward optimization entry point.
 * prices: price series.
 * len: length of series.
 * window: size of each walk-forward window.
 * step: step size between windows.
 * out_period: best RSI period (output).
 * out_overbought: best overbought threshold (output).
 * out_oversold: best oversold threshold (output).
 */
void walk_forward_optimize_rsi(const double *prices, size_t len,
                               size_t window, size_t step,
                               size_t *out_period,
                               double *out_overbought,
                               double *out_oversold)
{
    /* Parameter grids */
    const size_t period_min = 5, period_max = 30;
    const double ob_min = 70.0, ob_max = 90.0, ob_step = 5.0;
    const double os_min = 10.0, os_max = 30.0, os_step = 5.0;

    double best_score = -1.0;
    size_t best_p = period_min;
    double best_ob = ob_min;
    double
