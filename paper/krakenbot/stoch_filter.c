#include <stdint.h>

int stoch_crossover_filter(uint32_t k, uint32_t d) {
    static uint32_t prev_k = 0, prev_d = 0;
    int cross = (prev_k < prev_d && k > d) || (prev_k > prev_d && k < d);
    prev_k = k;
    prev_d = d;
    return cross;
}
