#include <stddef.h>
#include <stdint.h>

static size_t cov_hits[256];

void skynet_bytecode_coverage(uint8_t op, size_t count) {
    if (op < 256) cov_hits[op] += count;
}

size_t skynet_bytecode_coverage_get(uint8_t op) {
    return op < 256 ? cov_hits[op] : 0;
}
