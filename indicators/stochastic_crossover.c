#include "stochastic_crossover.h"
#include <string.h>

static float find_highest(const float *arr, uint32_t len, uint32_t start) {
    float max = arr[start];
    for (uint32_t i = 1; i < len; i++) {
        uint32_t idx = (start + i) % len;
        if (arr[idx] > max) max = arr[idx];
    }
    return max;
}

static float find_lowest(const float *arr, uint32_t len, uint32_t start) {
    float min = arr[start];
    for (uint32_t i = 1; i < len; i++) {
        uint32_t idx = (start + i) % len;
        if (arr[idx] < min) min = arr[idx];
    }
    return min;
}

static float sma(const float *arr, uint32_t len, uint32_t start, uint32_t period) {
    float sum = 0.0f;
    for (uint32_t i = 0; i < period; i++) {
        uint32_t idx = (start + len - i) % len;
        sum += arr[idx];
    }
    return sum / period;
}

int stochastic_init(stochastic_state_t *state, const stochastic_config_t *config,
                    float *high_buf, float *low_buf, float *close_buf,
                    float *k_buf, float *d_buf, uint32_t max_len) {
    if (!state || !config || !high_buf || !low_buf || !close_buf || !k_buf || !d_buf) {
        return -1;
    }
    if (config->k_period == 0 || config->d_period == 0 || config->slowing == 0) {
        return -1;
    }
    if (max_len < config->k_period + config->slowing + config->d_period) {
        return -1;
    }

    state->config = config;
    state->high_history = high_buf;
    state->low_history = low_buf;
    state->close_history = close_buf;
    state->k_values = k_buf;
    state->d_values = d_buf;
    state->idx = 0;
    state->count = 0;
    state->initialized = 0;
    return 0;
}

stochastic_signal_t stochastic_update(stochastic_state_t *state, float high, float low, float close) {
    if (!state || !state->config) return STOCH_NONE;

    const stochastic_config_t *cfg = state->config;
    uint32_t idx = state->idx;

    state->high_history[idx] = high;
    state->low_history[idx] = low;
    state->close_history[idx] = close;

    state->count++;
    if (state->count < cfg->k_period) {
        state->idx = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
        return STOCH_NONE;
    }

    uint32_t lookback_start = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
    float highest_high = find_highest(state->high_history, cfg->k_period, lookback_start);
    float lowest_low = find_lowest(state->low_history, cfg->k_period, lookback_start);

    float raw_k = 0.0f;
    if (highest_high != lowest_low) {
        raw_k = 100.0f * (close - lowest_low) / (highest_high - lowest_low);
    }

    if (state->count < cfg->k_period + cfg->slowing - 1) {
        state->k_values[idx] = raw_k;
        state->idx = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
        return STOCH_NONE;
    }

    float slow_k = sma(state->k_values, cfg->k_period + cfg->slowing + cfg->d_period, idx, cfg->slowing);
    state->k_values[idx] = slow_k;

    if (state->count < cfg->k_period + cfg->slowing + cfg->d_period - 1) {
        state->idx = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
        return STOCH_NONE;
    }

    float slow_d = sma(state->k_values, cfg->k_period + cfg->slowing + cfg->d_period, idx, cfg->d_period);
    state->d_values[idx] = slow_d;

    if (!state->initialized) {
        state->initialized = 1;
        state->idx = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
        return STOCH_NONE;
    }

    uint32_t prev_idx = (idx + cfg->k_period + cfg->slowing + cfg->d_period - 1) %
                        (cfg->k_period + cfg->slowing + cfg->d_period);
    float prev_k = state->k_values[prev_idx];
    float prev_d = state->d_values[prev_idx];

    stochastic_signal_t signal = STOCH_NONE;
    if (prev_k <= prev_d && slow_k > slow_d) {
        signal = STOCH_BULLISH_CROSS;
    } else if (prev_k >= prev_d && slow_k < slow_d) {
        signal = STOCH_BEARISH_CROSS;
    }

    state->idx = (idx + 1) % (cfg->k_period + cfg->slowing + cfg->d_period);
    return signal;
}

float stochastic_get_k(const stochastic_state_t *state) {
    if (!state || !state->initialized) return 0.0f;
    uint32_t idx = (state->idx + state->config->k_period + state->config->slowing +
                    state->config->d_period - 1) %
                   (state->config->k_period + state->config->slowing + state->config->d_period);
    return state->k_values[idx];
}

float stochastic_get_d(const stochastic_state_t *state) {
    if (!state || !state->initialized) return 0.0f;
    uint32_t idx = (state->idx + state->config->k_period + state->config->slowing +
                    state->config->d_period - 1) %
                   (state->config->k_period + state->config->slowing + state->config->d_period);
    return state->d_values[idx];
}
