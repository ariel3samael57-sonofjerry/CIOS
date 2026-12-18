#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t base_us;
    uint64_t jitter_us;
    uint64_t seed;
} LatencyModel;

typedef struct {
    uint64_t ts_us;
    uint64_t latency_us;
    bool filled;
} OrderResult;

static uint64_t xorshift64(uint64_t *state) {
    uint64_t x = *state;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *state = x;
    return x;
}

OrderResult simulate_order(LatencyModel *model, uint64_t submit_ts_us) {
    uint64_t latency = model->base_us;
    if (model->jitter_us > 0) {
        uint64_t jitter = xorshift64(&model->seed) % model->jitter_us;
        latency += jitter;
    }
    uint64_t exec_ts = submit_ts_us + latency;
    bool filled = (exec_ts < 0xFFFFFFFFFFFFULL);
    return (OrderResult){
        .ts_us = exec_ts,
        .latency_us = latency,
        .filled = filled
    };
}

void init_latency_model(LatencyModel *model, uint64_t base, uint64_t jitter, uint64_t seed) {
    model->base_us = base;
    model->jitter_us = jitter;
    model->seed = seed ? seed : 0x123456789ABCDEFULL;
}

uint64_t get_exec_timestamp(const OrderResult *result) {
    return result->ts_us;
}
