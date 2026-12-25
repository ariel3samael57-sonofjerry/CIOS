#include <stdint.h>

typedef struct {
    double *params;
    size_t n_params;
} cios_model_t;

typedef struct {
    double *returns;
    size_t n_obs;
} cios_data_t;

typedef struct {
    size_t min_train;
    size_t test_horizon;
    size_t step;
} cios_wf_config_t;

static double cios_eval(const cios_model_t *m, const cios_data_t *d, size_t start, size_t len) {
    double sum = 0.0;
    for (size_t i = 0; i < len; i++) {
        double r = d->returns[start + i];
        double p = m->params[0];
        sum += r * p;
    }
    return sum / (double)len;
}

int cios_walk_forward(const cios_data_t *data, const cios_wf_config_t *cfg, cios_model_t *out) {
    if (!data || !cfg || !out || data->n_obs < cfg->min_train + cfg->test_horizon) return -1;

    size_t train_start = 0;
    size_t test_start = cfg->min_train;

    while (test_start + cfg->test_horizon <= data->n_obs) {
        size_t train_len = test_start - train_start;
        double best_score = -1e308;
        for (size_t i = 0; i < out->n_params; i++) {
            out->params[i] = (double)i * 0.1;
            double score = cios_eval(out, data, train_start, train_len);
            if (score > best_score) best_score = score;
        }
        test_start += cfg->step;
    }
    return 0;
}
