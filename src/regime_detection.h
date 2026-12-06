/* src/regime_detection.h - trend vs ranging regime filter for paper evolve.
 * Dual EMA slope + Wilder ADX on OHLC bars. Paper only: classifies bars
 * and aggregates per-regime backtest results; never touches orders,
 * keys or the live/paper switch. */
#ifndef CIOS_REGIME_DETECTION_H
#define CIOS_REGIME_DETECTION_H

#include <stddef.h>

typedef enum {
    REGIME_UNKNOWN = 0,   /* warm-up: not enough bars yet */
    REGIME_RANGE = 1,
    REGIME_TREND_UP = 2,
    REGIME_TREND_DOWN = 3
} regime_t;

/* Evolve genes: all tunable by paper evolve. */
typedef struct {
    int ema_fast;          /* default 20 */
    int ema_slow;          /* default 50 */
    int slope_lookback;    /* bars for EMA slope, default 5 */
    double min_slope;      /* min |relative slope| per bar for both EMAs, default 0.0005 */
    int adx_period;        /* Wilder period, default 14 */
    double adx_trend;      /* ADX at/above this = trending, default 25 */
} regime_config;

typedef enum { STRAT_TREND_FOLLOW = 0, STRAT_MEAN_REVERT = 1 } strategy_style;
typedef enum { SIDE_LONG = 0, SIDE_SHORT = 1 } trade_side;

typedef struct {
    int trades[4];
    int wins[4];
    double net_pnl[4];
} regime_stats;

void regime_default_config(regime_config *cfg);

/* Wilder ADX. adx[i] is 0 until 2*period bars are available.
 * Returns 0, or -1 on bad input (NULL arrays, period < 1, n < 2). */
int regime_adx(const double *high, const double *low, const double *close, size_t n,
               int period, double *adx);

/* Classify every bar. out[i] uses only bars 0..i (causal).
 * Returns 0, or -1 on bad input or fast >= slow. */
int regime_classify(const double *high, const double *low, const double *close, size_t n,
                    const regime_config *cfg, regime_t *out);

/* Filter: may a strategy of `style` open `side` in `regime`?
 * Trend-following trades only with the trend; mean reversion only in range. */
int regime_allows_entry(regime_t regime, strategy_style style, trade_side side);

/* Per-regime aggregation of closed paper trades (regime at entry bar). */
void regime_stats_reset(regime_stats *st);
void regime_stats_add(regime_stats *st, regime_t regime, double net_pnl);

#endif
