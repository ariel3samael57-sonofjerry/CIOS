#include <stdint.h>
#include <stddef.h>

typedef struct {
    double high;
    double low;
    double close;
} Bar;

typedef struct {
    double atr;
    double upper;
    double lower;
    int signal;
} AtrState;

static double calc_tr(const Bar *bar, const Bar *prev) {
    if (prev == NULL) return bar->high - bar->low;
    double hl = bar->high - bar->low;
    double hc = bar->high - prev->close;
    double lc = prev->close - bar->low;
    double tr = hl;
    if (hc > tr) tr = hc;
    if (lc > tr) tr = lc;
    return tr;
}

void update_atr(AtrState *state, const Bar *bar, const Bar *prev, double period) {
    double tr = calc_tr(bar, prev);
    if (state->atr == 0.0) {
        state->atr = tr;
    } else {
        state->atr = (state->atr * (period - 1.0) + tr) / period;
    }
    state->upper = bar->close + 2.0 * state->atr;
    state->lower = bar->close - 2.0 * state->atr;
    
    if (bar->close > state->upper) {
        state->signal = 1;
    } else if (bar->close < state->lower) {
        state->signal = -1;
    } else {
        state->signal = 0;
    }
}

int main(void) {
    return 0;
}
