/* SPDX-License-Identifier: MIT */
/* Paper evolve fitness with max drawdown penalty */

#include <stdint.h>
#include <stddef.h>

typedef struct {
    int64_t equity_peak;
    int64_t equity_trough;
    int64_t max_drawdown;
} drawdown_state_t;

static inline void drawdown_init(drawdown_state_t *s, int64_t initial_equity)
{
    s->equity_peak = initial_equity;
    s->equity_trough = initial_equity;
    s->max_drawdown = 0;
}

static inline void drawdown_update(drawdown_state_t *s, int64_t equity)
{
    if (equity > s->equity_peak) {
        s->equity_peak = equity;
        s->equity_trough = equity;
    } else if (equity < s->equity_trough) {
        s->equity_trough = equity;
        int64_t dd = s->equity_peak - s->equity_trough;
        if (dd > s->max_drawdown) {
            s->max_drawdown = dd;
        }
    }
}

/* Fitness = total_return - lambda * max_drawdown_pct */
int64_t paper_evolve_fitness(const int64_t *equity_curve, size_t n, int64_t lambda_bps)
{
    if (!equity_curve || n == 0) {
        return 0;
    }

    drawdown_state_t dd;
    drawdown_init(&dd, equity_curve[0]);

    for (size_t i = 1; i < n; i++) {
        drawdown_update(&dd, equity_curve[i]);
    }

    int64_t total_return = equity_curve[n - 1] - equity_curve[0];
    int64_t initial = equity_curve[0];

    if (initial == 0) {
        return total_return;
    }

    /* max_drawdown_pct in basis points */
    int64_t max_dd_bps = (dd.max_drawdown * 10000) / initial;

    /* Penalty = lambda_bps * max_dd_bps / 10000 */
    int64_t penalty = (lambda_bps * max_dd_bps) / 10000;

    return total_return - penalty;
}
