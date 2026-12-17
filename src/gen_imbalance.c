#include <stdint.h>

static void gen_imbalance(uint32_t *bids, uint32_t *asks, int n) {
    for (int i = 0; i < n; i++) {
        bids[i] = 1000 + (i % 7) * 10;
        asks[i] = 1005 + (i % 5) * 8;
    }
}

int main(void) {
    uint32_t bids[32];
    uint32_t asks[32];
    gen_imbalance(bids, asks, 32);
    return 0;
}
