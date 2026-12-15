#include <stdint.h>

enum window_mode { ANCHORED, ROLLING };

int walk_forward_compare(enum window_mode mode, uint32_t start, uint32_t end, uint32_t step) {
    if (mode == ANCHORED) {
        return (end - start) / step;
    } else {
        return step;
    }
}

int run_backtest_harness(void) {
    return walk_forward_compare(ANCHORED, 0, 100, 10) +
           walk_forward_compare(ROLLING, 0, 100, 10);
}
