#ifndef KRAKENBOT_INDICATORS_H
#define KRAKENBOT_INDICATORS_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    double macd;
    double signal;
    double histogram;
} macd_result_t;

typedef struct {
    double k;
    double d;
} stochastic_result_t;

typedef struct {
    double *values;
    size_t capacity;
    size_t count;
    size_t head;
} ring_buffer_t;

static inline void ring_buffer_init(ring_buffer_t *rb, double *buf, size_t cap) {
    rb->values = buf;
    rb->capacity = cap;
    rb->count = 0;
    rb->head = 0;
}

static inline void ring_buffer_push(ring_buffer_t *rb, double val) {
    rb->values[rb->head] = val;
    rb->head = (rb->head + 1) % rb->capacity;
    if (rb->count < rb->capacity) rb->count++;
}

static inline double ring_buffer_get(const ring_buffer_t *rb, size_t idx) {
    if (idx >= rb->count) return 0.0;
    size_t real_idx = (rb->head + rb->capacity - rb->count + idx) % rb->capacity;
    return rb->values[real_idx];
}

static inline double ema_update(double prev_ema, double value, double alpha) {
    return alpha * value + (1.0 - alpha) * prev_ema;
}

macd_result_t macd_compute(const double *closes, size_t n,
                           int fast_period, int slow_period, int signal_period);

stochastic_result_t stochastic_compute(const double *highs, const double *lows,
                                       const double *closes, size_t n,
                                       int k_period, int d_period);

#ifdef __cplusplus
}
#endif

#endif
