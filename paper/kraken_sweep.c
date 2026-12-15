#include <stdint.h>

static int kraken_sweep(uint32_t w1, uint32_t w2, uint32_t w3) {
    int score = 0;
    score += (w1 > w2) ? 1 : -1;
    score += (w2 > w3) ? 1 : -1;
    score += (w3 > w1) ? 1 : -1;
    return score;
}
