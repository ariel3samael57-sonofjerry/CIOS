#include <stdint.h>
static int fib_retrace(uint64_t high, uint64_t low, uint64_t price) {
    uint64_t diff = high - low;
    uint64_t levels[3] = {diff * 618 / 1000, diff * 500 / 1000, diff * 382 / 1000};
    for (int i = 0; i < 3; i++) if (price == low + levels[i]) return 1;
    return 0;
}
