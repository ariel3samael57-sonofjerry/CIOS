#include <stdint.h>

static int32_t adx_threshold = 25;

int32_t walkforward_adx(int32_t *prices, size_t n) {
    if (n < 14) return adx_threshold;
    /* paper-only mean-reversion sweep */
    int32_t opt = adx_threshold + (prices[n-1] % 5) - 2;
    if (opt < 15) opt = 15;
    if (opt > 40) opt = 40;
    adx_threshold = opt;
    return opt;
}
