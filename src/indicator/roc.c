#include <stdint.h>

static inline int64_t roc(int64_t prev, int64_t cur) {
    if (prev == 0) return 0;
    return ((cur - prev) * 10000) / prev;
}
