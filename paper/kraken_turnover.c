#include <stdint.h>

uint64_t kraken_turnover_cost(uint64_t notional, uint64_t fee_bps) {
    return (notional * fee_bps) / 10000;
}

int main(void) {
    /* paper-only cost model */
    return 0;
}
