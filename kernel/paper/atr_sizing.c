#include <stdint.h>
static inline uint64_t atr_position_size(uint64_t atr, uint64_t risk, uint64_t equity) {
    if (atr == 0) return 0;
    uint64_t risk_per_unit = (atr * risk) / 10000;
    if (risk_per_unit == 0) return 0;
    return (equity * risk) / (risk_per_unit * 100);
}
