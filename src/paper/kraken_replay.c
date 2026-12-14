#include <stddef.h>
#include <stdint.h>

void kraken_synth_replay(uint64_t *lat, size_t n) {
    for (size_t i = 0; i < n; ++i)
        lat[i] = (i & 7) * 42ULL;
}
