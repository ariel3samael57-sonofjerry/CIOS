#include <stdint.h>

uint64_t paper_cost_impact(uint64_t qty, uint64_t price, uint64_t fee_bps) {
    uint64_t notional = qty * price;
    uint64_t fee = (notional * fee_bps) / 10000;
    return notional + fee;
}
