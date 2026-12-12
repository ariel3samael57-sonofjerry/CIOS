#include <stdint.h>

uint32_t drawdown_duration(uint64_t peak, uint64_t val, uint32_t bars) {
    static uint32_t dur;
    if (val < peak) dur += bars;
    else dur = 0;
    return dur;
}
