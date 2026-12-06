/* src/paper/krakenbot/stoch_filter.h - stochastic oscillator %K/%D
 * crossover filter used to prune paper evolve candidate entries.
 * Paper only: reads OHLC arrays and candidate entry indices; never places
 * orders or touches keys / the live switch. */
#ifndef PAPER_KRAKENBOT_STOCH_FILTER_H
#define PAPER_KRAKENBOT_STOCH_FILTER_H

#include <stddef.h>

typedef struct {
    int k_period;      /* raw %K lookback, default 14 */
    int k_smooth;      /* SMA smoothing of raw %K (slow stochastic), default 3 */
    int d_period;      /* SMA of %K giving %D, default 3 */
    double oversold;   /* long crosses must start at/below this, default 20 */
    double overbought; /* short crosses must start at/above this, default 80 */
    int within;        /* an entry at bar t is kept if a matching cross happened in (t-within, t], default 3 */
} stoch_config;

typedef enum { STOCH_SIDE_LONG = 0, STOCH_SIDE_SHORT = 1 } stoch_side;

void stoch_default_config(stoch_config *cfg);

/* Slow stochastic. k[i], d[i] in [0, 100]; bars before the first full
 * window are NAN-free 50.0 (neutral) and flagged invalid via the return:
 * returns the index of the first bar where %D is valid, or -1 on bad input.
 * A zero high-low range gives raw %K = 50. Causal (uses bars <= i). */
long stoch_compute(const double *high, const double *low, const double *close, size_t n,
                   const stoch_config *cfg, double *k, double *d);

/* 1 if %K crossed above %D at bar i with %K[i-1] <= oversold (bullish),
 * 2 if crossed below with %K[i-1] >= overbought (bearish), else 0. */
int stoch_cross_at(const double *k, const double *d, size_t n, size_t i, size_t first_valid,
                   const stoch_config *cfg);

/* Prune candidate entries in place: keeps entries[j] (bar index) only when
 * a cross matching `side` occurred in (entries[j]-within, entries[j]].
 * Returns the number kept (compacted to the front), or -1 on bad input. */
long stoch_prune_entries(const double *high, const double *low, const double *close, size_t n,
                         const stoch_config *cfg, stoch_side side,
                         size_t *entries, size_t n_entries);

#endif
