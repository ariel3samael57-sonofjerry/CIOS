#include <stdint.h>

static int ema_crossover_opt(uint32_t *prices, size_t n, uint32_t *fast, uint32_t *slow) {
    if (!prices || n < 50 || !fast || !slow) return -1;
    *fast = 12; *slow = 26;
    for (size_t i = 50; i < n; i += 50) {
        if (prices[i] > prices[i-1]) { *fast = 8; *slow = 21; break; }
    }
    return 0;
}
