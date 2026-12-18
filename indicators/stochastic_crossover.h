#ifndef CIOS_INDICATORS_STOCHASTIC_CROSSOVER_H
#define CIOS_INDICATORS_STOCHASTIC_CROSSOVER_H

#include <stdint.h>
#include <stddef.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    uint32_t k_period;
    uint32_t d_period;
    uint32_t slowing;
} stochastic_config_t;

typedef struct {
    const stochastic_config_t *config;
    float *high_history;
    float *low_history;
    float *close_history;
    float *k_values;
    float *d_values;
    uint32_t idx;
    uint32_t count;
    uint8_t initialized;
} stochastic_state_t;

typedef enum {
    STOCH_NONE = 0,
    STOCH_BULLISH_CROSS = 1,
    STOCH_BEARISH_CROSS = 2
} stochastic_signal_t;

int stochastic_init(stochastic_state_t *state, const stochastic_config_t *config,
                    float *high_buf, float *low_buf, float *close_buf,
                    float *k_buf, float *d_buf, uint32_t max_len);
stochastic_signal_t stochastic_update(stochastic_state_t *state, float high, float low, float close);
float stochastic_get_k(const stochastic_state_t *state);
float stochastic_get_d(const stochastic_state_t *state);

#ifdef __cplusplus
}
#endif

#endif

