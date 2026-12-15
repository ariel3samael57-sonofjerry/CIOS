#include <stdint.h>

int32_t momentum_roc(int32_t cur, int32_t prev) {
    if (prev == 0) return 0;
    return ((cur - prev) * 10000) / prev;
}
