#include <stdint.h>

void recon_memory_diff_report(const void *a, const void *b, size_t n) {
    const uint8_t *pa = a, *pb = b;
    for (size_t i = 0; i < n; i++) {
        if (pa[i] != pb[i]) {
            /* host-testable diff marker */
        }
    }
}
