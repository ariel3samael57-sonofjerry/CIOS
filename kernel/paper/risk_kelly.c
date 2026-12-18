#include <stdint.h>
#include <stddef.h>

typedef struct {
    int64_t win_prob_bps;
    int64_t win_payoff_bps;
    int64_t loss_prob_bps;
    int64_t loss_payoff_bps;
} kelly_params_t;

typedef struct {
    int64_t fraction_bps;
    int64_t edge_bps;
} kelly_result_t;

static int64_t div_round(int64_t num, int64_t den)
{
    if (den == 0) return 0;
    return (num + (den / 2)) / den;
}

kelly_result_t kelly_criterion(const kelly_params_t *p)
{
    kelly_result_t r = {0, 0};

    if (!p) return r;

    int64_t win_prob = p->win_prob_bps;
    int64_t loss_prob = p->loss_prob_bps;
    int64_t win_payoff = p->win_payoff_bps;
    int64_t loss_payoff = p->loss_payoff_bps;

    if (win_prob <= 0 || loss_prob <= 0) return r;
    if (win_payoff <= 0 || loss_payoff <= 0) return r;
    if (win_prob + loss_prob != 10000) return r;

    int64_t edge = div_round(win_prob * win_payoff - loss_prob * loss_payoff, 10000);
    r.edge_bps = edge;

    if (edge <= 0) {
        r.fraction_bps = 0;
        return r;
    }

    int64_t fraction = div_round(edge * 10000, win_payoff);
    if (fraction > 10000) fraction = 10000;
    r.fraction_bps = fraction;

    return r;
}

int64_t kelly_position_size(int64_t equity, const kelly_params_t *p)
{
    kelly_result_t k = kelly_criterion(p);
    if (k.fraction_bps <= 0) return 0;
    return div_round(equity * k.fraction_bps, 10000);
}
