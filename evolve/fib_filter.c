#include <stdint.h>
static inline int fib_filter(uint64_t price, uint64_t high, uint64_t low) {
    uint64_t range = high - low;
    uint64_t retr = (price - low) * 1000 / range;
    return (retr == 236 || retr == 382 || retr == 618);
}
