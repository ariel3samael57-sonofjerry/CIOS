#include <math.h>
#include <stdbool.h>

typedef struct {
    double initial_capital;
    double risk_per_trade;
    double win_rate;
    double win_size;
    double loss_size;
} RoRParams;

double cios_risk_of_ruin(const RoRParams *p) {
    if (!p || p->initial_capital <= 0.0 || p->risk_per_trade <= 0.0 ||
        p->win_rate < 0.0 || p->win_rate > 1.0 || p->win_size <= 0.0 ||
        p->loss_size <= 0.0) {
        return 1.0;
    }

    double expected_value = (p->win_rate * p->win_size) -
                            ((1.0 - p->win_rate) * p->loss_size);

    if (expected_value <= 0.0) {
        return 1.0;
    }

    double risk_amount = p->initial_capital * p->risk_per_trade;
    double max_losses = p->initial_capital / risk_amount;

    double p_win = p->win_rate;
    double p_loss = 1.0 - p_win;

    double ratio = p_loss / p_win;

    if (ratio == 1.0) {
        return 1.0 - (max_losses / (1.0 / expected_value));
    }

    double ror = pow(ratio, max_losses);

    if (ror < 0.0) ror = 0.0;
    if (ror > 1.0) ror = 1.0;

    return ror;
}

bool cios_is_paper_only(void) {
    return true;
}
