#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t seed;
    uint32_t window;
    uint32_t threshold;
} StochasticFilter;

static uint64_t xorshift64(uint64_t *state) {
    uint64_t x = *state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *state = x;
    return x;
}

bool stochastic_filter_init(StochasticFilter *f, uint64_t seed, uint32_t window, uint32_t threshold) {
    if (!f || window == 0 || threshold == 0 || threshold > window) return false;
    f->seed = seed ? seed : 0x123456789abcdef0ULL;
    f->window = window;
    f->threshold = threshold;
    return true;
}

bool stochastic_filter_step(StochasticFilter *f, int32_t price_delta) {
    if (!f) return false;
    uint64_t r = xorshift64(&f->seed);
    uint32_t noise = (uint32_t)(r % f->window);
    int32_t signal = price_delta + (int32_t)noise - (int32_t)(f->window / 2);
    return signal > 0;
}

bool stochastic_filter_regime(StochasticFilter *f, const int32_t *deltas, uint32_t len) {
    if (!f || !deltas || len < f->window) return false;
    uint32_t bullish = 0;
    for (uint32_t i = 0; i < len; i++) {
        if (stochastic_filter_step(f, deltas[i])) bullish++;
    }
    return bullish >= f->threshold;
}

bool stochastic_filter_test(void) {
    StochasticFilter f;
    if (!stochastic_filter_init(&f, 42, 10, 6)) return false;
    int32_t deltas[] = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
    return stochastic_filter_regime(&f, deltas, 10);
}
