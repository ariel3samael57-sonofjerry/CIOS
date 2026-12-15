#include <stdint.h>
static inline int64_t roc_filter(int64_t prev, int64_t cur) {
    return cur - prev;
}
