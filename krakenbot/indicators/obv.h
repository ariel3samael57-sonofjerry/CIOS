#ifndef KRAKENBOT_INDICATORS_OBV_H
#define KRAKENBOT_INDICATORS_OBV_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    int64_t obv;
    int64_t prev_close;
    int initialized;
} obv_state_t;

static inline void obv_init(obv_state_t *s) {
    s->obv = 0;
    s->prev_close = 0;
    s->initialized = 0;
}

static inline int64_t obv_update(obv_state_t *s, int64_t close, uint64_t volume) {
    if (!s->initialized) {
        s->prev_close = close;
        s->initialized = 1;
        return s->obv;
    }
    if (close > s->prev_close) {
        s->obv += (int64_t)volume;
    } else if (close < s->prev_close) {
        s->obv -= (int64_t)volume;
    }
    s->prev_close = close;
    return s->obv;
}

static inline int64_t obv_value(const obv_state_t *s) {
    return s->obv;
}

#endif
