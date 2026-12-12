#include <stdint.h>

struct ohlc {
    uint64_t ts;
    int32_t o, h, l, c;
};

void synth_ohlc(struct ohlc *out, int n, uint64_t seed) {
    int32_t p = (int32_t)(seed & 0xffff) + 10000;
    for (int i = 0; i < n; i++) {
        int32_t d = ((int32_t)(seed >> (i % 32)) & 7) - 3;
        p += d;
        out[i].ts = seed + i;
        out[i].o = p;
        out[i].h = p + 2;
        out[i].l = p - 2;
        out[i].c = p + d;
    }
}
