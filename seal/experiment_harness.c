#include <stdint.h>
#include <stddef.h>

typedef struct {
    const char *name;
    int64_t min;
    int64_t max;
    int64_t step;
} seal_param_range_t;

typedef struct {
    const char *name;
    int64_t value;
} seal_param_binding_t;

typedef struct {
    const seal_param_range_t *ranges;
    size_t range_count;
    void (*run_fn)(const seal_param_binding_t *bindings, size_t count, void *ctx);
    void *ctx;
} seal_sweep_config_t;

typedef struct {
    int64_t *indices;
    size_t count;
    int64_t total;
} seal_sweep_state_t;

static int64_t seal_sweep_total_combinations(const seal_param_range_t *ranges, size_t count) {
    int64_t total = 1;
    for (size_t i = 0; i < count; i++) {
        int64_t range_size = (ranges[i].max - ranges[i].min) / ranges[i].step + 1;
        if (range_size <= 0) return 0;
        total *= range_size;
    }
    return total;
}

static void seal_sweep_init_state(seal_sweep_state_t *state, const seal_param_range_t *ranges, size_t count) {
    state->count = count;
    state->indices = (int64_t *)ranges;
    for (size_t i = 0; i < count; i++) {
        state->indices[i] = 0;
    }
    state->total = seal_sweep_total_combinations(ranges, count);
}

static int seal_sweep_next_binding(const seal_sweep_state_t *state,
                                    const seal_param_range_t *ranges,
                                    seal_param_binding_t *bindings) {
    for (size_t i = 0; i < state->count; i++) {
        int64_t idx = state->indices[i];
        bindings[i].name = ranges[i].name;
        bindings[i].value = ranges[i].min + idx * ranges[i].step;
    }
    return 1;
}

static int seal_sweep_advance(seal_sweep_state_t *state, const seal_param_range_t *ranges) {
    for (size_t i = 0; i < state->count; i++) {
        int64_t idx = state->indices[i];
        int64_t max_idx = (ranges[i].max - ranges[i].min) / ranges[i].step;
        if (idx < max_idx) {
            state->indices[i]++;
            for (size_t j = 0; j < i; j++) {
                state->indices[j] = 0;
            }
            return 1;
        }
    }
    return 0;
}

void seal_run_parameter_sweep(const seal_sweep_config_t *config) {
    if (!config || !config->ranges || config->range_count == 0 || !config->run_fn) {
        return;
    }

    seal_sweep_state_t state;
    seal_sweep_init_state(&state, config->ranges, config->range_count);

    seal_param_binding_t *bindings = (seal_param_binding_t *)config->ctx;
    if (!bindings) {
        return;
    }

    for (int64_t iter = 0; iter < state.total; iter++) {
        seal_sweep_next_binding(&state, config->ranges, bindings);
        config->run_fn(bindings, config->range_count, config->ctx);
        if (!seal_sweep_advance(&state, config->ranges)) {
            break;
        }
    }
}

typedef struct {
    int64_t best_value;
    seal_param_binding_t *best_bindings;
    size_t binding_count;
    int (*objective_fn)(const seal_param_binding_t *bindings, size_t count, void *ctx);
    void *ctx;
} seal_optimizer_state_t;

void seal_run_grid_search(const seal_sweep_config_t *config,
                           int (*objective_fn)(const seal_param_binding_t *, size_t, void *),
                           void *opt_ctx,
                           seal_param_binding_t *out_best_bindings,
                           int64_t *out_best_value) {
    if (!config || !objective_fn || !out_best_bindings || !out_best_value) {
        return;
    }

    seal_optimizer_state_t opt_state = {
        .best_value = INT64_MIN,
        .best_bindings = out_best_bindings,
        .binding_count = config->range_count,
        .objective_fn = objective_fn,
        .ctx = opt_ctx
    };

    seal_sweep_config_t sweep_config = *config;
    sweep_config.ctx = &opt_state;
    sweep_config.run_fn = [](const seal_param_binding_t *bindings, size_t count, void *ctx) {
        seal_optimizer_state_t *state = (seal_optimizer_state_t *)ctx;
        int64_t value = state->objective_fn(bindings, count, state->ctx);
        if (value > state->best_value) {
            state->best_value = value;
            for (size_t i = 0; i < state->binding_count; i++) {
                state->best_bindings[i] = bindings[i];
            }
        }
    };

    seal_run_parameter_sweep(&sweep_config);
    *out_best_value = opt_state.best_value;
}

