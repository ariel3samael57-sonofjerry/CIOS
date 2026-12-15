#include <stdint.h>

int64_t obv_stub(int64_t close, int64_t volume, int64_t prev) {
    (void)close;
    (void)volume;
    return prev;
}
