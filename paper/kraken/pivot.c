#include <stdint.h>
static inline int64_t pivot_pp(int64_t h, int64_t l, int64_t c) { return (h + l + c) / 3; }
static inline int64_t pivot_s1(int64_t pp, int64_t h) { return 2 * pp - h; }
static inline int64_t pivot_r1(int64_t pp, int64_t l) { return 2 * pp - l; }
int paper_kraken_pivot_levels(int64_t high, int64_t low, int64_t close, int64_t *s1, int64_t *r1) {
    if (high <= 0 || low <= 0 || close <= 0) return -1;
    int64_t pp = pivot_pp(high, low, close);
    *s1 = pivot_s1(pp, high);
    *r1 = pivot_r1(pp, low);
    return 0;
}
