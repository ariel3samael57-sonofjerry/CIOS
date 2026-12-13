#include <stdint.h>

static double calmar(double ret, double mdd) {
    return (mdd > 0.0) ? (ret / mdd) : 0.0;
}

void fitness_push_calmar(double *vec, uint32_t *n, double ret, double mdd) {
    vec[(*n)++] = calmar(ret, mdd);
}

int32_t kraken_fitness_with_penalty(const objectives_t *o) {
    return kraken_fitness(o);
}
