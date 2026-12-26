#ifndef BREAKOUT_H
#define BREAKOUT_H

#include <stddef.h>
#include <stdbool.h>

/* Donchian Channel breakout detection.
 * period: lookback window size (must be >=1).
 * idx: index of the current candle (0-based, must be >= period).
 * Returns true if close[idx] breaks above the highest high of the previous
 * period candles (up) or below the lowest low (down). */
bool donchian_breakout_up(const float *high, const float *close,
                          size_t len, size_t period, size_t idx);
bool donchian_breakout_down(const float *low, const float *close,
                            size_t len, size_t period, size_t idx);

/* Keltner Channel breakout detection.
 * multiplier scales the ATR component.
 * Returns true if close[idx] breaks above (up) or below (down) the channel. */
bool keltner_breakout_up(const float *close, const float *high,
                         const float *low, size_t len,
                         size_t period, float multiplier, size_t idx);
bool keltner_breakout_down(const float *close, const float *high,
                           const float *low, size_t len,
                           size_t period, float multiplier, size_t idx);

#endif /* BREAKOUT_H */
