/* src/paper/krakenbot/mtf_align.h - multi-timeframe trend alignment check
 * for paper backtest reports. Resamples base bars (e.g. 5m) into higher
 * timeframes by timestamp bucket, classifies each completed higher-TF bar
 * as up/down/flat versus its EMA, and reports how trades that entered with
 * or against the higher-TF trend performed. Paper only: reads backtest
 * arrays; never places orders or touches keys / the live switch. */
#ifndef PAPER_KRAKENBOT_MTF_ALIGN_H
#define PAPER_KRAKENBOT_MTF_ALIGN_H

#include <stddef.h>
#include <stdint.h>

#define MTF_MAX_TF 4

/* Per-bar direction of the higher timeframe `tf_sec` as known at base bar i.
 * Causal: base bar i (timestamp ts[i], bucket floor(ts/tf)) only sees
 * higher-TF bars whose bucket is strictly earlier, i.e. fully closed before
 * bar i's bucket opened. dir[i] = +1 when the last closed HTF close is above
 * its EMA(ema_period) by more than tol (relative), -1 when below by more
 * than tol, 0 otherwise or before ema_period HTF bars exist.
 * ts must be non-decreasing. Returns the number of completed HTF bars seen,
 * or -1 on bad input. */
long mtf_direction(const int64_t *ts, const double *close, size_t n, int64_t tf_sec,
                   int ema_period, double tol, signed char *dir);

typedef struct {
    int ntf;
    const signed char *dir[MTF_MAX_TF];   /* each length n, from mtf_direction */
} mtf_view;

/* side: +1 long, -1 short. Returns the number of timeframes agreeing with
 * side at bar i (0..ntf); *against gets the number pointing the other way. */
int mtf_agree(const mtf_view *v, size_t i, int side, int *against);

typedef enum { MTF_ALIGNED = 0, MTF_MIXED = 1, MTF_AGAINST = 2 } mtf_bucket;

typedef struct {
    int trades[3];
    int wins[3];
    double net[3];
} mtf_report;

void mtf_report_reset(mtf_report *r);

/* Classify a closed paper trade by alignment at its entry bar and add it:
 * ALIGNED when every TF agrees, AGAINST when any TF points the other way,
 * MIXED otherwise (some flat). Returns the bucket, or -1 on bad input. */
int mtf_report_add(mtf_report *r, const mtf_view *v, size_t entry_bar, int side, double net_pnl);

/* Write a one-line summary ("aligned n=.. win=..% net=.. | mixed ... |
 * against ...") into buf. Returns snprintf's result. */
int mtf_report_format(const mtf_report *r, char *buf, size_t len);

#endif
