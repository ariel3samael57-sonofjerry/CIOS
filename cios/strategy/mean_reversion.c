#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    uint32_t index;
} PricePoint;

typedef struct {
    double mean;
    double std_dev;
    double upper;
    double lower;
    bool valid;
} BollingerState;

void bollinger_update(BollingerState *state, const PricePoint *points, uint32_t count) {
    if (!state || !points || count < 2) {
        if (state) state->valid = false;
        return;
    }

    double sum = 0.0;
    for (uint32_t i = 0; i < count; i++) {
        sum += points[i].price;
    }
    state->mean = sum / (double)count;

    double variance_sum = 0.0;
    for (uint32_t i = 0; i < count; i++) {
        double diff = points[i].price - state->mean;
        variance_sum += diff * diff;
    }
    state->std_dev = variance_sum / (double)count;

    state->upper = state->mean + 2.0 * state->std_dev;
    state->lower = state->mean - 2.0 * state->std_dev;
    state->valid = true;
}

bool mean_reversion_signal(const BollingerState *state, double current_price) {
    if (!state || !state->valid) return false;
    if (current_price < state->lower) return true;
    if (current_price > state->upper) return false;
    return false;
}
