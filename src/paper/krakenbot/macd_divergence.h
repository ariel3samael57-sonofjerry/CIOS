/* src/paper/krakenbot/macd_divergence.h - MACD divergence detector for
 * paper-only Kraken-bot backtests. Reads close prices; never places
 * orders or touches keys / the live switch. */
#ifndef PAPER_KRAKENBOT_MACD_DIVERGENCE_H
#define PAPER_KRAKENBOT_MACD_DIVERGENCE_H

#include <stddef.h>

typedef enum {
    MACD_DIV_NONE = 0,
    MACD_DIV_BULLISH = 1, /* price lower low, MACD higher low   */
    MACD_DIV_BEARISH = 2  /* price higher high, MACD lower high */
} macd_div_kind;

typedef struct {
    int fast;          /* fast EMA period, default 12 */
    int slow;          /* slow EMA period, default 26 */
    int signal;        /* signal EMA period, default 9 */
    int pivot_span;    /* bars each side that define a swing pivot, default 3 */
    int max_gap;       /* max bars between the two pivots compared, default 60 */
    double min_price_move; /* min relative price move between pivots, default 0.002 */
} macd_div_config;

typedef struct {
    macd_div_kind kind;
    size_t prev_pivot;  /* index of the earlier pivot */
    size_t pivot;       /* index of the later pivot */
    size_t confirm_at;  /* first bar where the later pivot is confirmed (no lookahead) */
    double price_prev, price_now;
    double macd_prev, macd_now;
} macd_div_event;

void macd_div_default_config(macd_div_config *cfg);

/* MACD line (fast EMA - slow EMA), signal line and histogram for `close`.
 * Outputs may be NULL. Returns 0 on success, -1 on bad input
 * (NULL close, n < slow, non-positive periods, fast >= slow). */
int macd_compute(const double *close, size_t n, int fast, int slow, int signal,
                 double *macd, double *sig, double *hist);

/* Detect divergences between close price swing pivots and the MACD line.
 * Pivots are only used once confirmed (pivot_span bars later), so the
 * result is causal and safe for backtests. Writes at most `max_events`
 * events in chronological order of confirmation and returns the number
 * written, or -1 on bad input. */
int macd_divergence_detect(const double *close, size_t n, const macd_div_config *cfg,
                           macd_div_event *events, size_t max_events);

/* Latest signal as of bar `t` (inclusive): the kind of the most recent
 * event with confirm_at in (t - within, t], else MACD_DIV_NONE. */
macd_div_kind macd_divergence_signal_at(const macd_div_event *events, int count,
                                        size_t t, size_t within);

#endif
