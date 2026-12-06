#include <stdint.h>

typedef struct { float k, d; } stoch_t;

int stoch_crossover(stoch_t p, stoch_t c) {
    if (p.k < p.d && c.k > c.d) return 1;
    if (p.k > p.d && c.k < c.d) return -1;
    return 0;
}
