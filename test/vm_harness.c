#include <stdint.h>

int vm_test_harness(uint8_t *code, size_t len) {
  if (!code || !len) return -1;
  /* minimal testnet deploy check */
  if (len > 4096) return -2;
  return 0;
}
