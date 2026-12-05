/* SPDX-License-Identifier: Apache-2.0 */
/* CIOS kernel - volatility-targeted position sizing simulator */
/* Paper/testnet only. No mainnet, no real wallets, no secrets. */

#include <stdint.h>
#include <stddef.h>

/* Freestanding: no libc. Use compiler builtins for math. */
#if defined(__GNUC__) || defined(__clang__)
# define cios_sqrtf __builtin_sqrtf
# define cios_fabsf __builtin_fabsf
#else
# error "Compiler builtins required for freestanding math"
#endif

/* Configuration constants */
#define VOL_WINDOW_DEFAULT     20
#define VOL_TARGET_DEFAULT     0.15f   /* 15% annualized target vol */
#define MAX_LEVERAGE_DEFAULT   3.0f
#define MIN_POSITION_DEFAULT   0.0f
#define MAX_POSITION_DEFAULT   1.0f
#define EPSILON                1e-8f

typedef struct {
    float   window;          /* lookback window for vol estimation */
    float   target_vol;      /* annualized volatility target */
    float   max_leverage;    /* maximum position multiplier */
    float   min_position;    /* minimum position size (fraction of equity) */
    float   max_position;    /* maximum position size (fraction of equity) */
} vol_sizing_config_t;

typedef struct {
    float   *returns;        /* circular buffer of log returns */
    size_t  capacity;        /* buffer capacity (window size) */
    size_t  count;           /* number of valid entries */
    size_t  head;            /* next write index */
    float   sum_sq;          /* sum of squared returns for incremental var */
    float   current_vol;     /* current estimated daily vol */
} vol_estimator_t;

typedef struct {
    vol_sizing_config_t config;
    vol_estimator_t     estimator;
    float               equity;        /* current equity */
    float               position;      /* current position (fraction of equity) */
} vol_sizing_state_t;

/* Initialize configuration with defaults */
static inline void vol_sizing_config_default(vol_sizing_config_t *cfg)
{
    cfg->window       = (float)VOL_WINDOW_DEFAULT;
    cfg->target_vol   = VOL_TARGET_DEFAULT;
    cfg->max_leverage = MAX_LEVERAGE_DEFAULT;
    cfg->min_position = MIN_POSITION_DEFAULT;
    cfg->max_position = MAX_POSITION_DEFAULT;
}

/* Initialize estimator */
static inline int vol_estimator_init(vol_estimator_t *est, size_t window)
{
    if (window < 2) return -1;
    est->returns = (float *)0; /* Caller must allocate: window * sizeof(float) */
    est->capacity = window;
    est->count = 0;
    est->head = 0;
    est->sum_sq = 0.0f;
    est->current_vol = 0.0f;
    return 0;
}

/* Update estimator with new log return; returns updated daily vol */
static inline float vol_estimator_update(vol_estimator_t *est, float log_return)
{
    float old_val = 0.0f;
    if (est->count == est->capacity) {
        old_val = est->returns[est->head];
        est->sum_sq -= old_val * old_val;
    } else {
        est->count++;
    }
    est->returns[est->head] = log_return;
    est->sum_sq += log_return * log_return;
    est->head = (est->head + 1) % est->capacity;

    if (est->count >= 2) {
        float variance = est->sum_sq / (float)est->count;
        est->current_vol = cios_sqrtf(variance);
    }
    return est->current_vol;
}

/* Compute position size from current vol estimate */
static inline float vol_sizing_compute_position(const vol_sizing_config_t *cfg,
                                                 float daily_vol)
{
    if (daily_vol <= EPSILON) return cfg->max_position;

    /* Annualize daily vol (sqrt(252) trading days) */
    float ann_vol = daily_vol * cios_sqrtf(252.0f);
    if (ann_vol <= EPSILON) return cfg->max_position;

    /* Target position = target_vol / realized_vol */
    float target_pos = cfg->target_vol / ann_vol;

    /* Apply leverage cap */
    if (target_pos > cfg->max_leverage) target_pos = cfg->max_leverage;

    /* Clamp to position bounds */
    if (target_pos < cfg->min_position) target_pos = cfg->min_position;
    if (target_pos > cfg->max_position) target_pos = cfg->max_position;

    return target_pos;
}

/* Main simulator step: update with price, return new position size */
float vol_sizing_step(vol_sizing_state_t *state, float price, float prev_price)
{
    if (prev_price <= 0.0f || price <= 0.0f) return state->position;

    /* Log return */
    float log_ret = 0.0f;
    /* freestanding log approximation: ln(x) ≈ 2 * atanh((x-1)/(x+1)) */
    float ratio = price / prev_price;
    float z = (ratio - 1.0f) / (ratio + 1.0f);
    log_ret = 2.0f * (z + z*z*z/3.0f + z*z*z*z*z/5.0f); /* atanh series */

    /* Update vol estimator */
    float daily_vol = vol_estimator_update(&state->estimator, log_ret);

    /* Compute new position */
    float new_pos = vol_sizing_compute_position(&state->config, daily_vol);
    state->position = new_pos;

    return new_pos;
}

/* Initialize full simulator state */
int vol_sizing_init(vol_sizing_state_t *state, const vol_sizing_config_t *cfg,
                     float *returns_buffer, size_t window, float initial_equity)
{
    if (!state || !cfg || !returns_buffer || window < 2) return -1;

    state->config = *cfg;
    state->equity = initial_equity;
    state->position = cfg->min_position;

    int rc = vol_estimator_init(&state->estimator, window);
    if (rc != 0) return rc;
    state->estimator.returns = returns_buffer;

    return 0;
}

/* Get current position without updating */
static inline float vol_sizing_get_position(const vol_sizing_state_t *state)
{
    return state->position;
}

/* Get current volatility estimate (daily) */
static inline float vol_sizing_get_daily_vol(const vol_sizing_state_t *state)
{
    return state->estimator.current_vol;
}

/* Get annualized volatility estimate */
static inline float vol_sizing_get_annual_vol(const vol_sizing_state_t *state)
{
    return state->estimator.current_vol * cios_sqrtf(252.0f);
}
