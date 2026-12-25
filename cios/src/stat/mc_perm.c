#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t seed;
    uint64_t state;
} mc_rng_t;

static uint64_t mc_next(mc_rng_t *r) {
    r->state = r->state * 6364136223846793005ULL + 1442695040888963407ULL;
    return r->state;
}

static void mc_shuffle(double *arr, size_t n, mc_rng_t *r) {
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = (size_t)(mc_next(r) % (i + 1));
        double tmp = arr[i];
        arr[i] = arr[j];
        arr[j] = tmp;
    }
}

static double mc_sum(const double *arr, size_t n) {
    double s = 0.0;
    for (size_t i = 0; i < n; i++) s += arr[i];
    return s;
}

bool mc_perm_test(const double *returns, size_t n, double observed_stat,
                  size_t n_perms, uint64_t seed, double *p_value) {
    if (!returns || n == 0 || n_perms == 0 || !p_value) return false;

    double *perm = (double *)__builtin_alloca(n * sizeof(double));
    for (size_t i = 0; i < n; i++) perm[i] = returns[i];

    mc_rng_t rng = { .seed = seed, .state = seed ? seed : 0x123456789abcdefULL };
    size_t count = 0;

    for (size_t k = 0; k < n_perms; k++) {
        mc_shuffle(perm, n, &rng);
        double stat = mc_sum(perm, n);
        if (stat >= observed_stat) count++;
    }

    *p_value = (double)(count + 1) / (double)(n_perms + 1);
    return true;
}
