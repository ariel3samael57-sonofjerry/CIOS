#include <stdint.h>
static void gen_synth_book(uint64_t *ticks, size_t n) {
    for (size_t i = 0; i < n; i++) {
        ticks[i] = 100000 + (i % 100);
    }
}
