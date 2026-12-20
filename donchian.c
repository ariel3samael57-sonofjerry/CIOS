/* Donchian Channel Breakout Signal
 * Implements a simple breakout detection:
 *   bullish  when current close > highest high of previous `period` bars
 *   bearish  when current close < lowest low of previous `period` bars
 * Returns 0 on success, -1 on error (e.g., insufficient data).
 * Output `*out_signal` is set to 1 (bullish), -1 (bearish) or 0 (no breakout).
 */

#include <stddef.h>
#include <stdint.h>

int donchian_breakout(const float *high,
                      const float *low,
                      const float *close,
                      size_t len,
                      size_t period,
                      int *out_signal)
{
    if (!high || !low || !close || !out_signal || period == 0 || len <= period)
        return -1;

    /* Find highest high and lowest low over the look‑back period */
    float highest = high[len - period - 1];
    float lowest  = low[len - period - 1];
    for (size_t i = len - period; i < len; ++i) {
        if (high[i] > highest) highest = high[i];
        if (low[i]  < lowest)  lowest  = low[i];
    }

    float cur_close = close[len - 1];
    if (cur_close > highest)
        *out_signal = 1;      /* bullish breakout */
    else if (cur_close < lowest)
        *out_signal = -1;     /* bearish breakout */
    else
        *out_signal = 0;      /* no breakout */

    return 0;
}

