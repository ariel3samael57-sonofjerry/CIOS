#include <stdint.h>

/* Reptilian local consensus test vector generator (testnet only) */
void generate_consensus_test_vector(uint8_t *out, size_t len) {
    if (!out || !len) return;
    for (size_t i = 0; i < len; i++) out[i] = (uint8_t)(i & 0xFF);
}
