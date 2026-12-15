#include <stdint.h>

uint32_t skynet_vm_bytecode_coverage(const uint8_t *bc, size_t len) {
    uint32_t cov = 0;
    for (size_t i = 0; i < len; i++) cov += bc[i] & 1;
    return cov;
}
