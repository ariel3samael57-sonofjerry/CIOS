#include <stdint.h>
#include <stddef.h>

uint64_t recon_dataset_checksum(const void *data, size_t len) {
    const uint8_t *p = data;
    uint64_t c = 0;
    for (size_t i = 0; i < len; i++) c = c * 131 + p[i];
    return c;
}
