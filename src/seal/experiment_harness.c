#include <stdint.h>

/* paper/testnet only; no mainnet, no keys */
void seal_param_sweep_runner(uint32_t start, uint32_t end, uint32_t step) {
    for (uint32_t p = start; p < end; p += step) {
        /* placeholder sweep step */
        (void)p;
    }
}
