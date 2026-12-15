#include <stdint.h>
/* paper-only fib retrace for strategy screening */
static const float fib_levels[5] = {0.236f,0.382f,0.5f,0.618f,0.786f};
int paper_fib_screen(uint32_t price, uint32_t high, uint32_t low) {
    if (high <= low) return 0;
    uint32_t range = high - low;
    for (int i=0;i<5;i++) {
        uint32_t lvl = high - (uint32_t)(range * fib_levels[i]);
        if (price == lvl) return 1;
    }
    return 0;
}
