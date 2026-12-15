#include <stdint.h>

static inline int rsi_confluence(uint64_t *rsi1, uint64_t *rsi2, uint64_t *rsi3, size_t n) {
    if (!rsi1 || !rsi2 || !rsi3 || n == 0) return 0;
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        if (rsi1[i] > 50 && rsi2[i] > 50 && rsi3[i] > 50) count++;
        else if (rsi1[i] < 50 && rsi2[i] < 50 && rsi3[i] < 50) count--;
    }
    return count;
}
