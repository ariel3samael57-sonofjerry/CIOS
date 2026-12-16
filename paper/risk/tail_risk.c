#include <stdint.h>

uint64_t generate_tail_risk_scenario(uint64_t base, uint64_t severity) {
    uint64_t extreme = base;
    if (severity > 5) {
        extreme = base * (severity - 3);
    }
    return extreme;
}
