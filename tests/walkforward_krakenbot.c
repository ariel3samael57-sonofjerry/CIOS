#include <stdint.h>
int walkforward_dual_ma(uint32_t *prices, int n) {
    if (n < 2) return 0;
    int fast = prices[n-1] > prices[n-2] ? 1 : -1;
    return fast;
}
