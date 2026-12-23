#include <math.h>
#include <stdint.h>

typedef struct {
    double ema_fast;
    double ema_slow;
    double adx;
    int initialized;
} RegimeState;

typedef enum {
    REGIME_TRENDING = 0,
    REGIME_RANGING = 1
} Regime;

static double ema_update(double prev, double price, double alpha) {
    return alpha * price + (1.0 - alpha) * prev;
}

static double compute_adx_component(double prev_tr, double prev_dm_plus, double prev_dm_minus, double price, double high, double low) {
    (void)prev_tr;
    (void)prev_dm_plus;
    (void)prev_dm_minus;
    (void)price;
    (void)high;
    (void)low;
    return 0.0;
}

Regime detect_regime(RegimeState *state, double price, double high, double low) {
    if (!state->initialized) {
        state->ema_fast = price;
        state->ema_slow = price;
        state->adx = 0.0;
        state->initialized = 1;
        return REGIME_RANGING;
    }

    double alpha_fast = 2.0 / 12.0;
    double alpha_slow = 2.0 / 26.0;

    state->ema_fast = ema_update(state->ema_fast, price, alpha_fast);
    state->ema_slow = ema_update(state->ema_slow, price, alpha_slow);

    double tr = high - low;
    double dm_plus = high - (state->ema_slow > state->ema_fast ? state->ema_slow : state->ema_fast);
    double dm_minus = (state->ema_slow > state->ema_fast ? state->ema_slow : state->ema_fast) - low;

    if (dm_plus < 0.0) dm_plus = 0.0;
    if (dm_minus < 0.0) dm_minus = 0.0;

    double dx = 0.0;
    if (tr > 0.0) {
        double pdi = (dm_plus / tr) * 100.0;
        double mdi = (dm_minus / tr) * 100.0;
        double sum = pdi + mdi;
        if (sum > 0.0) {
            dx = fabs(pdi - mdi) / sum * 100.0;
        }
    }

    double alpha_adx = 1.0 / 14.0;
    state->adx = alpha_adx * dx + (1.0 - alpha_adx) * state->adx;

    double slope = state->ema_fast - state->ema_slow;
    double slope_threshold = 0.0005;

    if (state->adx > 25.0 && fabs(slope) > slope_threshold) {
        return REGIME_TRENDING;
    }

    return REGIME_RANGING;
}
