#include <stdint.h>

int sc_vm_test_harness(uint8_t *code, size_t len) {
    if (!code || !len) return -1;
    uint32_t sum = 0;
    for (size_t i = 0; i < len; i++) sum += code[i];
    return (int)(sum & 0xFFFF);
}
