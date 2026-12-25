#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint64_t ts;
    uint64_t price;
    uint64_t vol;
} kraken_tick_t;

static uint64_t xorshift64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    *s = x;
    return x;
}

int synth_kraken_gen(kraken_tick_t *out, size_t n, uint64_t seed) {
    if (!out || n == 0) return -1;
    if (seed == 0) seed = 0x123456789abcdef0ULL;
    uint64_t s = seed;
    uint64_t price = 100000000ULL;
    uint64_t ts = 1700000000ULL;
    for (size_t i = 0; i < n; i++) {
        uint64_t r = xorshift64(&s);
        int64_t delta = (int64_t)(r % 2001) - 1000;
        if (price > (uint64_t)delta && delta < 0) {
            price += (uint64_t)(-delta);
        } else {
            price += (uint64_t)delta;
        }
        if (price < 1000000ULL) price = 1000000ULL;
        if (price > 1000000000ULL) price = 1000000000ULL;
        out[i].ts = ts + i * 1000ULL;
        out[i].price = price;
        out[i].vol = (r >> 32) % 1000000ULL + 1ULL;
    }
    return 0;
}

int synth_kraken_gen_test(void) {
    kraken_tick_t buf[10];
    if (synth_kraken_gen(buf, 10, 42) != 0) return 1;
    if (buf[0].price == 0 || buf[9].price == 0) return 1;
    if (buf[0].ts != 1700000000ULL) return 1;
    if (buf[9].ts != 1700000009000ULL) return 1;
    return 0;
}
