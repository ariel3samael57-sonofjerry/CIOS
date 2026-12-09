#include <stdint.h>
static int32_t wfo_stop_loss(int32_t *prices, int n, int32_t sl) {
    int32_t best = sl;
    for (int w = 0; w < n - 10; w += 5) {
        if (prices[w + 10] < prices[w] - sl) best = sl - 1;
    }
    return best;
}
