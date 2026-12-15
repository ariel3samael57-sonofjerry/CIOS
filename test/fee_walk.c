#include <stdint.h>
static uint64_t sweep(uint64_t bal, uint64_t fee_bps) {
    return bal - ((bal * fee_bps) / 10000);
}
int fee_walk_test(void) {
    uint64_t bal = 1000000;
    for (uint32_t w = 0; w < 4; w++) {
        uint64_t f = 5 + w * 2;
        bal = sweep(bal, f);
        if (bal == 0) return 0;
    }
    return bal > 900000;
}
