/* src/paper/krakenbot/cci.h - Commodity Channel Index for paper-only
 * Kraken-bot indicators. Reads OHLC arrays; never touches orders, keys or
 * the live/paper switch. */
#ifndef PAPER_KRAKENBOT_CCI_H
#define PAPER_KRAKENBOT_CCI_H

#include <stddef.h>

#define CCI_DEFAULT_PERIOD 20
#define CCI_LAMBERT 0.015   /* Lambert's constant: ~70-80% of values in [-100, 100] */

/* CCI_t = (TP_t - SMA(TP, period)_t) / (0.015 * MeanDev(TP, period)_t),
 * TP = (high + low + close) / 3. out[i] is written for every bar; bars
 * before the first full window (i < period - 1) and windows with zero mean
 * deviation get 0.0. Uses only bars <= i (causal).
 * Returns the index of the first valid bar (period - 1), or -1 on bad input
 * (NULL arrays, period < 2, n < period). */
long cci_compute(const double *high, const double *low, const double *close,
                 size_t n, int period, double *out);

typedef enum { CCI_SIG_NONE = 0, CCI_SIG_LONG = 1, CCI_SIG_SHORT = 2 } cci_signal;

/* Zero-lag threshold cross at bar i (i >= 1):
 * LONG when CCI crosses up through -level (leaving oversold),
 * SHORT when it crosses down through +level (leaving overbought). */
cci_signal cci_signal_at(const double *cci, size_t n, size_t i, double level);

#endif
