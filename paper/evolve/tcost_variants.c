#include <stdint.h>

uint64_t tcost_fee(uint64_t amt, uint32_t bps) {
    return (amt * bps) / 10000;
}

uint64_t tcost_slip(uint64_t amt, uint32_t impact_bps) {
    return (amt * impact_bps) / 10000;
}

uint64_t tcost_total(uint64_t amt, uint32_t fee_bps, uint32_t slip_bps) {
    return tcost_fee(amt, fee_bps) + tcost_slip(amt, slip_bps);
}
