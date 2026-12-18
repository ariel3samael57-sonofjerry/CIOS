#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MC_MAX_SAMPLES 10000
#define MC_MAX_PARAMS 16

typedef struct {
    double *returns;
    size_t n_returns;
    double *params;
    size_t n_params;
} mc_dataset_t;

typedef struct {
    double observed_stat;
    double p_value;
    double *null_distribution;
    size_t n_permutations;
} mc_result_t;

static double mc_sharpe(const double *returns, size_t n) {
    if (n < 2) return 0.0;
    double mean = 0.0, m2 = 0.0;
    for (size_t i = 0; i < n; i++) {
        double delta = returns[i] - mean;
        mean += delta / (i + 1);
        m2 += delta * (returns[i] - mean);
    }
    double std = sqrt(m2 / (n - 1));
    return std > 0 ? mean / std * sqrt(252.0) : 0.0;
}

static void mc_shuffle_params(double *params, size_t n, uint64_t *seed) {
    for (size_t i = n - 1; i > 0; i--) {
        *seed = *seed * 6364136223846793005ULL + 1442695040888963407ULL;
        size_t j = (*seed >> 33) % (i + 1);
        double tmp = params[i];
        params[i] = params[j];
        params[j] = tmp;
    }
}

static double mc_compute_statistic(const mc_dataset_t *data, const double *params) {
    double *signals = calloc(data->n_returns, sizeof(double));
    if (!signals) return 0.0;

    for (size_t i = 0; i < data->n_returns; i++) {
        double signal = 0.0;
        for (size_t p = 0; p < data->n_params; p++) {
            signal += params[p] * data->returns[i];
        }
        signals[i] = signal > 0 ? data->returns[i] : -data->returns[i];
    }

    double stat = mc_sharpe(signals, data->n_returns);
    free(signals);
    return stat;
}

mc_result_t mc_permutation_test(const mc_dataset_t *data, size_t n_permutations, uint64_t seed) {
    mc_result_t result = {0};
    result.n_permutations = n_permutations < MC_MAX_SAMPLES ? n_permutations : MC_MAX_SAMPLES;
    result.null_distribution = calloc(result.n_permutations, sizeof(double));

    double *perm_params = malloc(data->n_params * sizeof(double));
    memcpy(perm_params, data->params, data->n_params * sizeof(double));

    result.observed_stat = mc_compute_statistic(data, data->params);

    for (size_t i = 0; i < result.n_permutations; i++) {
        mc_shuffle_params(perm_params, data->n_params, &seed);
        result.null_distribution[i] = mc_compute_statistic(data, perm_params);
    }

    size_t count_extreme = 0;
    for (size_t i = 0; i < result.n_permutations; i++) {
        if (result.null_distribution[i] >= result.observed_stat) {
            count_extreme++;
        }
    }
    result.p_value = (double)(count_extreme + 1) / (result.n_permutations + 1);

    free(perm_params);
    return result;
}

void mc_result_free(mc_result_t *result) {
    free(result->null_distribution);
    result->null_distribution = NULL;
    result->n_permutations = 0;
}
