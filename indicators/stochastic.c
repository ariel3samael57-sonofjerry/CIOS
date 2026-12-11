#include <stdint.h>

double cios_stochastic(double close, double low, double high) {
    static double minl = 1e9, maxh = -1e9;
    if (low < minl) minl = low;
    if (high > maxh) maxh = high;
    double range = maxh - minl;
    if (range <= 0.0) return 50.0;
    return 100.0 * (close - minl) / range;
}

typedef struct {
    double k;
    double d;
} StochasticState;

void stochastic_init(StochasticState *s) {
    s->k = 0.0;
    s->d = 0.0;
}

void stochastic_update(StochasticState *s, double price, double high, double low, int period, int smooth_k, int smooth_d) {
    if (period <= 0 || smooth_k <= 0 || smooth_d <= 0) return;
    
    double raw_k = 0.0;
    if (high > low) {
        raw_k = 100.0 * (price - low) / (high - low);
    } else {
        raw_k = 50.0;
    }

    if (smooth_k == 1) {
        s->k = raw_k;
    } else {
        s->k = (s->k * (smooth_k - 1) + raw_k) / smooth_k;
    }

    if (smooth_d == 1) {
        s->d = s->k;
    } else {
        s->d = (s->d * (smooth_d - 1) + s->k) / smooth_d;
    }
}

double stochastic_get_k(const StochasticState *s) {
    return s->k;
}

double stochastic_get_d(const StochasticState *s) {
    return s->d;
}
#include <stdint.h>
#include <stddef.h>

typedef struct {
    float k;
    float d;
} StochasticState;

int stochastic_init(StochasticState *state, int period, int smooth_k, int smooth_d) {
    if (!state || period <= 0 || smooth_k <= 0 || smooth_d <= 0) {
        return -1;
    }
    state->k = 0.0f;
    state->d = 0.0f;
    return 0;
}

int stochastic_update(StochasticState *state, float price, float high, float low, int period) {
    if (!state || period <= 0) {
        return -1;
    }
    float range = high - low;
    if (range <= 0.0f) {
        state->k = 50.0f;
    } else {
        state->k = ((price - low) / range) * 100.0f;
    }
    state->d = state->d * 0.5f + state->k * 0.5f;
    return 0;
}

float stochastic_get_k(const StochasticState *state) {
    if (!state) return 0.0f;
    return state->k;
}

float stochastic_get_d(const StochasticState *state) {
    if (!state) return 0.0f;
    return state->d;
}
