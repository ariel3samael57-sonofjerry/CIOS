#include <stdint.h>

static inline int32_t roc_confirm_paper(int64_t cur, int64_t prev, int32_t thresh) {
    if (prev == 0) return 0;
    int64_t roc = ((cur - prev) * 10000) / prev;
    if (roc > thresh) return 1;
    if (roc < -thresh) return -1;
    return 0;
}
