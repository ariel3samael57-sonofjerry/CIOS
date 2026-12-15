#include <stdint.h>

/* multi-objective weights */
static const double profit_factor_w = 0.55;
static const double recovery_factor_w = 0.35;

double cios_get_profit_factor_weight(void) { return profit_factor_w; }
double cios_get_recovery_factor_weight(void) { return recovery_factor_w; }

static const float multi_obj_weights[4] = {
    0.25f, /* sharpe */
    0.35f, /* profit_factor */
    0.20f, /* max_drawdown */
    0.20f  /* win_rate */
};

float get_profit_factor_weight(void) { return multi_obj_weights[1]; }
