#include <stdint.h>

int32_t pivot_reversal(int32_t h, int32_t l, int32_t c, int32_t prev_c) {
    int32_t pp = (h + l + c) / 3;
    int32_t s1 = 2 * pp - h;
    int32_t r1 = 2 * pp - l;
    if (prev_c > r1 && c < r1) return 1;
    if (prev_c < s1 && c > s1) return -1;
    return 0;
}
