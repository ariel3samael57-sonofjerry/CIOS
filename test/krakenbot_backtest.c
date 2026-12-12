#include <stdint.h>
static uint32_t noise_seed = 0xC105;
void kraken_backtest_noise(uint32_t *delay) {
    noise_seed = noise_seed * 1103515245 + 12345;
    *delay = (noise_seed >> 16) & 0xFF;
}
