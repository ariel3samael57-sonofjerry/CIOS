#include <stdint.h>

double kraken_fitness(double obj, double lat) {
    return obj - 0.01 * lat;
}

void evolve_multi(double *pop, int n) {
    for (int i = 0; i < n; i++) pop[i] = kraken_fitness(pop[i], 5.0);
}

/* Paper-only Monte-Carlo permutation test (freestanding C11) */
int32_t kraken_permutation_test(const int32_t *edge, int32_t n,
                                int32_t perms, uint64_t seed) {
    if (n < 2 || perms < 1) return 0;
    int32_t orig = 0;
    for (int32_t i = 0; i < n; i++) orig += edge[i];
    int32_t better = 0;
    uint64_t s = seed ? seed : 0xC10C10C10C10C10ULL;
    for (int32_t p = 0; p < perms; p++) {
        int32_t sum = 0;
        for (int32_t i = 0; i < n; i++) {
            s = s * 6364136223846793005ULL + 1;
            sum += (s & 1) ? edge[i] : -edge[i];
        }
        if (sum >= orig) better++;
    }
    return better;
}
