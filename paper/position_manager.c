#include <stdint.h>

void paper_kraken_partial_fill(uint64_t *position, uint64_t fill) {
    if (fill > 0) {
        *position += fill / 2;
    }
}
