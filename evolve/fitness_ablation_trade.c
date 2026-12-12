#include <stdint.h>
int32_t fitness_ablate_trade_duration(int32_t dur, int32_t base) {
    if (dur <= 0) return base;
    return base - (dur / 10);
}
