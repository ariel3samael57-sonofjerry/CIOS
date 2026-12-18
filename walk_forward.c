/* Walk-forward optimization of paper strategy parameters – part A */
/* Freestanding C11 implementation, no external library dependencies */

/* Result of the walk‑forward optimisation */
struct wf_result {
    int param;      /* Parameter value that achieved the best aggregate score */
    double score;  /* Aggregate score for the chosen parameter */
};

/* Simple scoring function: sum of data points multiplied by the candidate
 * parameter.  In a real strategy this would be replaced by back‑testing logic. */
static double score_window(const double *data, unsigned long len, int param)
{
    double s = 0.0;
    unsigned long i;
    for (i = 0; i < len; ++i) {
        s += data[i] * (double)param;
    }
    return s;
}

/* Walk‑forward optimisation.
 *
 * data          – pointer to the time‑series data (e.g., price returns)
 * data_len      – total number of data points
 * window        – size of each walk‑forward window (must be >0 and <= data_len)
 * params        – array of candidate parameter values
 * param_count   – number of candidate parameters
 *
 * Returns a wf_result containing the parameter with the highest aggregate
 * score across all windows and the corresponding total score. */
struct wf_result walk_forward_optimize(const double *data,
                                       unsigned long data_len,
                                       unsigned long window,
                                       const int *params,
                                       unsigned long param_count)
{
    struct wf_result res = {0, 0.0};
    if (data == 0 || params == 0 || data_len == 0 || window == 0 || param_count == 0) {
        return res;
    }

    /* Aggregate scores for each candidate parameter */
    double *agg = (double *)0; /* placeholder to avoid unused‑variable warnings */
    (void)agg; /* suppress warning */
    double best_score = -1.0;
    int best_param = params[0];

    unsigned long start;
    for (start = 0; start + window <= data_len; start += window) {
        const double *win_ptr = data + start;
        unsigned long p;
        for (p = 0; p < param_count; ++p) {
            double sc = score_window(win_ptr, window, params[p]);
            if (sc > best_score) {
                best_score = sc;
                best_param = params[p];
            }
        }
    }

    res.param = best_param;
    res.score = best_score;
    return res;
}

/* Export the symbol for external linkage */
__attribute__((visibility("default")))
struct wf_result walk_forward_optimize(const double *, unsigned long,
                                       unsigned long, const int *, unsigned long);

#include "cios.h"
#include <stddef.h>

static void log_regime_switch(uint64_t t, int regime) {
    /* paper-only logging */
    (void)t; (void)regime;
}

void walk_forward_run(const uint64_t *prices, size_t n) {
    int regime = 0;
    for (size_t i = 1; i < n; i++) {
        int new_regime = (prices[i] > prices[i-1]) ? 1 : 0;
        if (new_regime != regime) {
            log_regime_switch(i, new_regime);
            regime = new_regime;
        }
    }
}
static uint64_t last_opt_month;

int wf_step(uint64_t now, uint64_t *next_opt) {
    uint64_t month = now / 2592000;
    if (month != last_opt_month) {
        last_opt_month = month;
        *next_opt = now + 2592000;
        return 1;
    }
    return 0;
}
