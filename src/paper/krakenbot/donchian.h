/* src/paper/krakenbot/donchian.h - Donchian channel breakout detector for
 * paper-only Kraken-bot strategy candidates. Reads OHLC arrays; never
 * places orders or touches keys / the live switch. */
#ifndef PAPER_KRAKENBOT_DONCHIAN_H
#define PAPER_KRAKENBOT_DONCHIAN_H

#include <stddef.h>

typedef struct {
    int period;          /* channel lookback in bars, default 20 */
    double min_width;    /* min (upper-lower)/mid channel width to accept a breakout, default 0.0 */
    double buffer;       /* close must clear the band by this fraction, default 0.0 */
} donchian_config;

typedef enum { DONCHIAN_NONE = 0, DONCHIAN_LONG = 1, DONCHIAN_SHORT = 2 } donchian_signal;

void donchian_default_config(donchian_config *cfg);

/* Channel of the PRIOR `period` bars (excludes bar i, so a breakout at i is
 * judged against a band that does not contain it - no lookahead):
 * upper[i] = max(high[i-period .. i-1]), lower[i] = min(low[...]).
 * Bars i < period get upper = lower = 0. Returns 0, or -1 on bad input. */
int donchian_channel(const double *high, const double *low, size_t n, int period,
                     double *upper, double *lower);

/* Breakout signal for every bar: LONG when close > upper*(1+buffer),
 * SHORT when close < lower*(1-buffer), only when the channel width passes
 * min_width. Writes sig[0..n-1]; returns the number of non-NONE signals,
 * or -1 on bad input. cfg NULL = defaults. */
int donchian_breakouts(const double *high, const double *low, const double *close, size_t n,
                       const donchian_config *cfg, donchian_signal *sig);

#endif
