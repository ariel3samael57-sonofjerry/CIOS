#include <stddef.h>
#include <stdint.h>
#include <string.h>

#define MAX_PARAMS 16
#define MAX_WINDOWS 256

typedef struct {
    double values[MAX_PARAMS];
    size_t count;
} param_set_t;

typedef struct {
    double sharpe;
    double pnl;
    double max_dd;
} metrics_t;

typedef struct {
    size_t train_start;
    size_t train_end;
    size_t test_start;
    size_t test_end;
} window_t;

typedef struct {
    window_t windows[MAX_WINDOWS];
    size_t count;
} walkforward_plan_t;

typedef metrics_t (*objective_fn_t)(const double *prices, size_t n, const param_set_t *params);

static void generate_windows(size_t n, size_t train_size, size_t test_size, size_t step, walkforward_plan_t *plan)
{
    plan->count = 0;
    size_t pos = 0;
    while (pos + train_size + test_size <= n && plan->count < MAX_WINDOWS) {
        window_t *w = &plan->windows[plan->count++];
        w->train_start = pos;
        w->train_end = pos + train_size;
        w->test_start = w->train_end;
        w->test_end = w->train_start + train_size + test_size;
        pos += step;
    }
}

static param_set_t optimize_window(const double *prices, const window_t *w, const param_set_t *bounds, objective_fn_t obj)
{
    param_set_t best = {0};
    best.count = bounds->count;
    double best_score = -1e100;

    param_set_t candidate = *bounds;
    for (size_t iter = 0; iter < 1000; iter++) {
        for (size_t i = 0; i < candidate.count; i++) {
            double range = bounds->values[i * 2 + 1] - bounds->values[i * 2];
            candidate.values[i] = bounds->values[i * 2] + range * ((double)rand() / RAND_MAX);
        }
        metrics_t m = obj(prices + w->train_start, w->train_end - w->train_start, &candidate);
        double score = m.sharpe;
        if (score > best_score) {
            best_score = score;
            best = candidate;
        }
    }
    return best;
}

metrics_t walkforward_optimize(const double *prices, size_t n,
                               const param_set_t *param_bounds,
                               size_t train_size, size_t test_size, size_t step,
                               objective_fn_t objective,
                               param_set_t *out_best_params,
                               metrics_t *out_oos_metrics)
{
    walkforward_plan_t plan;
    generate_windows(n, train_size, test_size, step, &plan);

    metrics_t aggregate = {0};
    double total_pnl = 0;
    double peak = 0;
    double max_dd = 0;
    size_t valid_windows = 0;

    for (size_t i = 0; i < plan.count; i++) {
        const window_t *w = &plan.windows[i];
        param_set_t best = optimize_window(prices, w, param_bounds, objective);

        metrics_t test_m = objective(prices + w->test_start, w->test_end - w->test_start, &best);

        total_pnl += test_m.pnl;
        if (total_pnl > peak) peak = total_pnl;
        double dd = peak - total_pnl;
        if (dd > max_dd) max_dd = dd;

        aggregate.sharpe += test_m.sharpe;
        aggregate.pnl += test_m.pnl;
        aggregate.max_dd = max_dd;
        valid_windows++;

        if (i == plan.count - 1 && out_best_params) {
            *out_best_params = best;
        }
    }

    if (valid_windows > 0) {
        aggregate.sharpe /= valid_windows;
    }

    if (out_oos_metrics) {
        *out_oos_metrics = aggregate;
    }
    return aggregate;
}
