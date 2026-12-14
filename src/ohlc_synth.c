#include <stdint.h>

struct ohlc {
    uint64_t t;
    uint64_t o, h, l, c;
};

void ohlc_synth(struct ohlc *dst, uint32_t n, uint64_t seed) {
    uint64_t p = seed ? seed : 100000;
    for (uint32_t i = 0; i < n; i++) {
        uint64_t r = (p * 1103515245 + 12345) & 0xffffffff;
        dst[i].t = 1700000000 + i * 60;
        dst[i].o = p;
        p = (p + (r % 200) - 100);
        dst[i].h = p + 50;
        dst[i].l = p - 50;
        dst[i].c = p;
    }
}
