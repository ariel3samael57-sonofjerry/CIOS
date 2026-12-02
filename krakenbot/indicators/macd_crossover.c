/* MACD Crossover Detection - Paper Trading Only */
/* Freestanding C11, no libc dependencies */

#ifndef KRAKENBOT_INDICATORS_MACD_CROSSOVER_H
#define KRAKENBOT_INDICATORS_MACD_CROSSOVER_H

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/* MACD configuration for paper trading */
typedef struct {
    size_t fast_period;      /* Fast EMA period (default 12) */
    size_t slow_period;      /* Slow EMA period (default 26) */
    size_t signal_period;    /* Signal line period (default 9) */
} macd_config_t;

/* MACD state for incremental calculation */
typedef struct {
    macd_config_t config;
    double fast_ema;         /* Fast EMA value */
    double slow_ema;         /* Slow EMA value */
    double signal_ema;       /* Signal line EMA value */
    double prev_macd;        /* Previous MACD value */
    double prev_signal;      /* Previous signal value */
    bool initialized;        /* Whether EMAs are warmed up */
    size_t sample_count;     /* Number of samples processed */
} macd_state_t;

/* Crossover signal types */
typedef enum {
    MACD_NONE = 0,           /* No crossover */
    MACD_BULLISH = 1,        /* MACD crosses above signal (buy signal) */
    MACD_BEARISH = -1        /* MACD crosses below signal (sell signal) */
} macd_signal_t;

/* MACD output values */
typedef struct {
    double macd;             /* MACD line (fast - slow) */
    double signal;           /* Signal line */
    double histogram;        /* MACD - signal */
    macd_signal_t crossover; /* Crossover detection */
} macd_result_t;

/* Initialize MACD state with configuration */
static inline void macd_init(macd_state_t *state, const macd_config_t *config)
{
    state->config = *config;
    state->fast_ema = 0.0;
    state->slow_ema = 0.0;
    state->signal_ema = 0.0;
    state->prev_macd = 0.0;
    state->prev_signal = 0.0;
    state->initialized = false;
    state->sample_count = 0;
}

/* Default configuration for paper trading */
static inline macd_config_t macd_default_config(void)
{
    macd_config_t cfg = {12, 26, 9};
    return cfg;
}

/* Update MACD with new price, return result */
macd_result_t macd_update(macd_state_t *state, double price);

/* Get current MACD values without updating */
macd_result_t macd_current(const macd_state_t *state);

#ifdef __cplusplus
}
#endif

#endif /* KRAKENBOT_INDICATORS_MACD_CROSSOVER_H */

/* Implementation */
#ifndef MACD_CROSSOVER_IMPL_ONLY

/* EMA smoothing factor: 2 / (period + 1) */
static inline double ema_alpha(size_t period)
{
    return 2.0 / (period + 1.0);
}

macd_result_t macd_update(macd_state_t *state, double price)
{
    macd_result_t result = {0};
    const macd_config_t *cfg = &state->config;

    /* Update fast EMA */
    if (state->sample_count == 0) {
        state->fast_ema = price;
        state->slow_ema = price;
    } else {
        double fast_alpha = ema_alpha(cfg->fast_period);
        double slow_alpha = ema_alpha(cfg->slow_period);
        state->fast_ema = price * fast_alpha + state->fast_ema * (1.0 - fast_alpha);
        state->slow_ema = price * slow_alpha + state->slow_ema * (1.0 - slow_alpha);
    }

    /* Calculate MACD line */
    double macd_line = state->fast_ema - state->slow_ema;

    /* Update signal line EMA */
    if (state->sample_count == 0) {
        state->signal_ema = macd_line;
    } else {
        double signal_alpha = ema_alpha(cfg->signal_period);
        state->signal_ema = macd_line * signal_alpha + state->signal_ema * (1.0 - signal_alpha);
    }

    /* Detect crossover after warmup */
    state->sample_count++;
    if (state->sample_count >= cfg->slow_period + cfg->signal_period) {
        state->initialized = true;

        /* Check for crossover: MACD crosses signal line */
        bool prev_above = state->prev_macd > state->prev_signal;
        bool curr_above = macd_line > state->signal_ema;

        if (!prev_above && curr_above) {
            result.crossover = MACD_BULLISH;
        } else if (prev_above && !curr_above) {
            result.crossover = MACD_BEARISH;
        } else {
            result.crossover = MACD_NONE;
        }
    } else {
        result.crossover = MACD_NONE;
    }

    /* Store for next iteration */
    state->prev_macd = macd_line;
    state->prev_signal = state->signal_ema;

    /* Populate result */
    result.macd = macd_line;
    result.signal = state->signal_ema;
    result.histogram = macd_line - state->signal_ema;

    return result;
}

macd_result_t macd_current(const macd_state_t *state)
{
    macd_result_t result = {0};
    if (!state->initialized) {
        result.crossover = MACD_NONE;
        return result;
    }
    result.macd = state->fast_ema - state->slow_ema;
    result.signal = state->signal_ema;
    result.histogram = result.macd - result.signal;
    result.crossover = MACD_NONE; /* Current only, no edge detection */
    return result;
}

#endif /* MACD_CROSSOVER_IMPL_ONLY */
