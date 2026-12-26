#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double max_drawdown;
    double current_equity;
    double peak_equity;
} KellyDrawdownState;

bool kelly_validate_drawdown(const KellyDrawdownState *state, double kelly_fraction) {
    if (state == NULL) return false;
    if (kelly_fraction < 0.0) return false;
    if (state->current_equity <= 0.0) return false;
    if (state->peak_equity <= 0.0) return false;
    if (state->max_drawdown < 0.0 || state->max_drawdown > 1.0) return false;

    double drawdown = (state->peak_equity - state->current_equity) / state->peak_equity;
    double max_allowed_fraction = (1.0 - state->max_drawdown) * (state->peak_equity / state->current_equity);

    return kelly_fraction <= max_allowed_fraction;
}

void kelly_update_peak(KellyDrawdownState *state) {
    if (state == NULL) return;
    if (state->current_equity > state->peak_equity) {
        state->peak_equity = state->current_equity;
    }
}

bool kelly_is_paper_only(void) {
    return true;
}

double kelly_compute_fraction(double win_prob, double win_amount, double loss_amount) {
    if (win_amount <= 0.0 || loss_amount <= 0.0) return 0.0;
    if (win_prob <= 0.0 || win_prob >= 1.0) return 0.0;

    double b = win_amount / loss_amount;
    double f = (b * win_prob - (1.0 - win_prob)) / b;
    return f > 0.0 ? f : 0.0;
}

bool kelly_validate_paper_only(const KellyDrawdownState *state, double kelly_fraction) {
    if (!kelly_is_paper_only()) return false;
    return kelly_validate_drawdown(state, kelly_fraction);
}
