#include <stdint.h>

/* paper kraken: stochastic %K/%D crossover (freestanding C11) */
int32_t stoch_xover(const int32_t *hi, const int32_t *lo, const int32_t *cl,
                    uint32_t n, int32_t *k, int32_t *d) {
    if (n < 14) return -1;
    int32_t hh = hi[0], ll = lo[0];
    for (uint32_t i = 1; i < 14; i++) {
        if (hi[i] > hh) hh = hi[i];
        if (lo[i] < ll) ll = lo[i];
    }
    int32_t num = cl[13] - ll;
    int32_t den = hh - ll;
    *k = (den == 0) ? 50 : (100 * num) / den;
    *d = (*k + 50) / 2; /* stub %D */
    return (*k > *d) ? 1 : ((*k < *d) ? -1 : 0);
}

typedef struct { float k, d; } stoch_t;

int stoch_crossover(stoch_t p, stoch_t c) {
    if (p.k < p.d && c.k > c.d) return 1;
    if (p.k > p.d && c.k < c.d) return -1;
    return 0;
}
