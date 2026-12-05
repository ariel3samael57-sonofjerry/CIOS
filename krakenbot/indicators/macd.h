#ifndef KRAKENBOT_INDICATORS_MACD_H
#define KRAKENBOT_INDICATORS_MACD_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    double ema_fast;
    double ema_slow;
    double signal;
    double histogram;
    int initialized;
} macd_state_t;

typedef struct {
    int fast_period;
    int slow_period;
    int signal_period;
} macd_config_t;

static inline macd_config_t macd_default_config(void)
{
    return (macd_config_t){12, 26, 9};
}

void macd_init(macd_state_t *state, const macd_config_t *config);

void macd_update(macd_state_t *state, const macd_config_t *config, double price);

static inline double macd_value(const macd_state_t *state)
{
    return state->ema_fast - state->ema_slow;
}

static inline double macd_signal(const macd_state_t *state)
{
    return state->signal;
}

static inline double macd_histogram(const macd_state_t *state)
{
    return state->histogram;
}

static inline int macd_ready(const macd_state_t *state)
{
    return state->initialized;
}

#ifdef __cplusplus
}
#endif

#endif
