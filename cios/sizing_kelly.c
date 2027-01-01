#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double win_rate;
    double win_amount;
    double loss_amount;
    double bankroll;
} cios_kelly_params_t;

typedef struct {
    double fraction;
    bool valid;
} cios_kelly_result_t;

cios_kelly_result_t cios_kelly_fraction(const cios_kelly_params_t *p) {
    cios_kelly_result_t r = {0.0, false};
    if (!p) return r;
    if (p->bankroll <= 0.0) return r;
    if (p->win_amount <= 0.0 || p->loss_amount <= 0.0) return r;
    if (p->win_rate < 0.0 || p->win_rate > 1.0) return r;

    double b = p->win_amount / p->loss_amount;
    double q = 1.0 - p->win_rate;
    if (q <= 0.0) return r;

    double f = (b * p->win_rate - q) / b;
    if (f < 0.0) f = 0.0;
    if (f > 1.0) f = 1.0;

    r.fraction = f;
    r.valid = true;
    return r;
}
