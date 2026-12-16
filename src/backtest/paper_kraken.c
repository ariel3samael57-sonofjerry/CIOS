#include <stdint.h>
static int walk_forward_regime(uint64_t *prices, int n, int window) {
    for (int i = window; i < n; i += window) {
        int shift = (prices[i] > prices[i-1]) ? 1 : -1;
        if (shift) prices[i] += shift;
    }
    return 0;
}
