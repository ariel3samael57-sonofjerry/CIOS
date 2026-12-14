#include <stdint.h>

static int32_t walk_forward_4h(const int32_t *prices, int32_t len) {
    int32_t equity = 10000;
    for (int32_t i = 4; i < len; i += 4) {
        if (prices[i] > prices[i-4]) equity += 10;
        else equity -= 10;
    }
    return equity;
}
